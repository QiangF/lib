import sys, re
import numpy as np
import pandas as pd
import shapely
from matplotlib import pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
import pyroll.core as core
import pyroll.interface_friction
from shapely.affinity import rotate, translate
from .utils import *
from .bulging import *

# stands is a list of numpy rec_array includes roll speed, e, r0, dr
# grooves is a dictionary of numpy rec_array include groove profile

def parse_stand_table(stand_table):
    df = pd.read_csv(stand_table, delimiter = "|", skipinitialspace = True, comment = "#")
    df.fillna(0, inplace = True)
    df.columns = df.columns.str.replace(' ', '')
    df['groove']=df['groove'].str.replace(" ","")
    # df['adjust']=df['adjust'].str.replace(" ","")
    for col in ['vl', ]:
        # convert m to mm
        df[col]=df[col] * 1000
    # convert temperature to K
    df['T'] += 273
    df['stand']=df['stand'].astype(int).astype(str)
    return df

def parse_stand_positions(stand_positions):
    fs = open(stand_positions, 'r', encoding="utf-8")
    fs.readline()
    data = np.genfromtxt(fs,delimiter='|',usecols=(1,2,3), filling_values=0, missing_values=0)
    fs.close()
    positions = {}
    for i in data:
        key = str(int(i[0]))
        value = i[2]
        # m to mm
        positions[key] = value * 1000
    return positions

def parse_groove_table(groove_table):
    df = pd.read_csv(groove_table, delimiter = "|", skipinitialspace = True, comment = "*")
    df.fillna(0, inplace = True)
    df.columns = df.columns.str.replace(' ', '')
    df.set_index('groove', inplace=True)
    df.index = df.index.str.strip()
    return df

def plot_geom(out_profile, alpha = 0.5, color = 'k', fig = None, ax = None):
    if not fig:
        fig,ax = plt.subplots(figsize=(10,10), dpi=150)
    if isinstance(out_profile, shapely.LineString):
        ax.plot(*out_profile.xy, c="k")
    elif isinstance(out_profile, shapely.Polygon):
        ax.fill(*out_profile.boundary.xy, c=color, alpha=alpha)
        ax.fill(*out_profile.boundary.xy, c=color, fill=False)
    ax.axis("off")
    ax.set_aspect("equal")
    fig.patch.set_alpha(0)
    fig.set_constrained_layout(True)

def create_groove(groove_name, grooves):
    groove = grooves.loc[groove_name]
    groove_name = groove_name.lower().strip(' ')
    groove_type = re.sub(r'[.\(\)\-0-9]', '', groove_name)
    if groove_type == 'box':
        shape = core.BoxGroove(ground_width=groove['a'], usable_width=groove['A'], depth=groove['h'], r1=groove['r'], r2=groove['R'])
    elif groove_type in ['ov', 'ova', 'ovc', 'ove', 'ovf']:
        shape = core.CircularOvalGroove(depth=groove['h'], r1=groove['r'], r2=groove['R'])
    elif groove_type == 'ovp':
        shape = core.Oval3RadiiFlankedGroove(usable_width=groove['A'], depth=groove['h'], r1=groove['r'], r2=groove['R1'], r3=groove['R'], flank_angle=90 - groove['alpha'])
    elif groove_type == 'r':
        shape = core.FalseRoundGroove(depth=groove['h'], r1=groove['r'], r2=groove['R'])
    # bo,rd21,rd23,rd24,rd25,frd
    elif groove_name.startswith('rd2') or groove_name.startswith('frd') or groove_name.startswith('bo'):
        shape = core.Oval3RadiiGroove(usable_width=groove['A'], depth=groove['h'], r1=0.0, r2=groove['R1'], r3=groove['R'])
    elif groove_type == 'rf':
        shape = core.Oval3RadiiGroove(usable_width=groove['A'], depth=groove['h'], r1=groove['r'], r2=groove['R1'], r3=groove['R'])
    else: # rd7,rd8,rd10,rd11,rd12,rd13,rd14
        shape = core.FalseRoundGroove(depth=groove['h'], r1=0.0, r2=groove['R'])
    return shape

def use_previous_value(stands, i, coefficient):
    if stands.iloc[i][coefficient] < sys.float_info.epsilon and i >= 1 :
        col = stands.columns.get_loc(coefficient)
        stands.iloc[i, col]=stands.iloc[i - 1, col]

def create_roll_pass(stands, positions, grooves, convection_c, disk_element_count = 30):
    roll_passes = []
    for i in range(len(stands)):
        use_previous_value(stands, i, 'cool_c')
        use_previous_value(stands, i, 'coulomb_f')
        stand = stands.iloc[i]
        stand_diameter = 2 * (stand['r0'] + stand['dr'])
        roll_pass = core.RollPass(
            coulomb_friction_coefficient=stand['coulomb_f'],
            disk_element_count=disk_element_count,
            front_tension=stand['f_tension'],
            back_tension=stand['b_tension'],
            label=stand['stand'] + ":" + stand['groove'],
            roll=core.Roll(
                groove=create_groove(stand['groove'], grooves),
                nominal_diameter=stand_diameter, 
                # poissons_ratio=0.3,
                # elastic_modulus=stand['modulus'],
                rotational_frequency=stand['vl']/np.pi/stand_diameter,
            ),
            # velocity=stand['vl'],
            gap=stand['e'],
            adjust_shape = stand['adjust'],
        )

        roll_pass.orientation = 'h' if i%2 == 0 else 'v'
        if stand['r_suppress']:
            roll_pass.rotation = False
        roll_passes.append(roll_pass)
        if i + 1 < len(stands):
            transport = core.Transport(
                label= stand['stand'] + ":" + "T",
                duration=(positions[stands.iloc[i + 1]['stand']] - positions[stands.iloc[i]['stand']])/stand['vl'],
                cooling_water_temperature = 273.15 + 20,
                # 水冷
                cooling_heat_transfer_coefficient=stand['cool_c'],
                # 空冷 30
                convection_heat_transfer_coefficient=convection_c,)
            roll_passes.append(transport)
    return roll_passes

def seq_getattr(sequence, *attrs):
    result = []
    for s in sequence:
        try:
            for attr in attrs:
                s = getattr(s, attr)
            result.append(s)
        except:
            continue
    return np.array(result)

def seq_plotProfile(sequence, col = 3, add_label = True, rotate_roll = True,  shape_adjust_function = LeeFinalShape):
    i = 1
    fig,ax0 = plt.subplots(figsize=(10,10), dpi=150)
    ax0.axis('off')
    rps = [s for s in sequence if isinstance(s,pyroll.core.DeformationUnit)]
    # pyroll.core.transport.transport.Transport
    geometry = []

    for i in range(len(rps)):
        row = int(np.ceil(len(rps)/col))
        ax = fig.add_subplot(row, col, i + 1)
        rp = rps[i]
        # if rp.adjust_shape == 'True':
        if rp.adjust_shape:
            try:
                out_cross_section = shape_adjust_function(rp.out_profile).adjust_cross_section_shape().cross_section
            except:
                out_cross_section = rp.out_profile.cross_section
        else:
            out_cross_section = rp.out_profile.cross_section
        roll_profile = translate(rp.roll.contour_line, yoff = rp.gap/2)
        roll_profile = [roll_profile, rotate(roll_profile, 180, origin = (0, 0))]
        # roll_profile = rp.contour_lines
        # breakpoint()
        if i % 2 == 1 and rotate_roll:
            out_cross_section = rotate(out_cross_section, 90, origin = (0, 0))
            roll_profile = [rotate(p, 90, origin = (0, 0)) for p in roll_profile]
        plot_geom(out_cross_section, 0.2, 'g', fig, ax)
        # plot_geom(roll_profile, 0.9, "k", fig, ax)
        plot_geom(roll_profile[0], 0.9, "k", fig, ax)
        plot_geom(roll_profile[1], 0.9, "k", fig, ax)
        if add_label:
            ax.text(0.0, 0.0, rp.label, fontsize=10, horizontalalignment = "center", verticalalignment='center')
        i += 1
        geometry.append(np.array([
        out_cross_section.width,
        out_cross_section.height,
        out_cross_section.perimeter,
        out_cross_section.area,
            rp.spread,
        (1 - rp.draught) * 100,
            rp.roll_force/1e6,
        ]))
    return fig, ax, geometry

def check_profile(sequence, stand_no):
    fig,ax0 = plt.subplots(figsize=(10,10), dpi=150)
    ax0.axis('off')
    rps = [s for s in sequence if isinstance(s,pyroll.core.DeformationUnit)]
    stand_no = np.mod(stand_no, len(rps))
    out_cross_section = rps[stand_no - 1].out_profile.cross_section
    rp = rps[stand_no]
    roll_profile = translate(rp.roll.contour_line, yoff = rp.gap/2)
    roll_profile = [roll_profile, rotate(roll_profile, 180, origin = (0, 0))]
    if stand_no % 2 == 1:
        roll_profile = [rotate(p, 90, origin = (0, 0)) for p in roll_profile]
    else:
        out_cross_section = rotate(out_cross_section, 90, origin = (0, 0))
    plot_geom(out_cross_section, 0.2, 'g', fig, ax0)
    plot_geom(roll_profile[0], 0.9, "k", fig, ax0)
    plot_geom(roll_profile[1], 0.9, "k", fig, ax0)
    print("{}:width {:.2f} \nheight {:.2f} \np{:.2f} a{:.2f}".format(stand_no - 1,
                                                                     out_cross_section.width,
                                                                     out_cross_section.height,
                                                                     out_cross_section.perimeter,
                                                                     out_cross_section.area))


def adjust_rolling_table(stands, par_name, adjust_dict = None):
    stand = stands.columns.get_loc('stand')
    col = stands.columns.get_loc(par_name)
    for i in range(len(stands)):
        key = int(stands.iloc[i, stand])
        if adjust_dict and key in adjust_dict:
            stands.iloc[i, col] *= adjust_dict[key]

def dump_groove_curve(grooves):
    groove_curves = {}
    for i, g in grooves.iterrows():
        try:
            groove_curves[g.name] = create_groove(g.name, grooves).contour_points
        except:
            print(f'failed to solve groove: {g.name}')
    return groove_curves

def profile_circle(diameter, segment_no):
    '''create point list for circle, segement_no must be even'''
    # sketch coord
    #      y 轧辊方向  AB is the corner point
    #      ^
    #      B
    #
    #      O   A  -> x 观察方向
    size=diameter/2.0
    A_AB_angle_list = np.linspace(0.0, np.pi/4.0, segment_no)
    AB_B_angle_list = np.linspace(np.pi/4.0, np.pi/2.0, segment_no)
    A_AB_point_lists = [(size*np.cos(i),size*np.sin(i)) for i in A_AB_angle_list]
    AB_B_point_lists = [(size*np.cos(i),size*np.sin(i)) for i in AB_B_angle_list]
    return A_AB_point_lists, AB_B_point_lists

def profile_square(diameter, segment_no):
    '''create point list for circle, segement_no must be even'''
    # sketch coord
    #      y 轧辊方向  AB is the corner point
    #      ^
    #      B
    #
    #      O   A  -> x 观察方向
    size=diameter/2.0
    ds = size/segment_no
    A_AB_point_lists = [(size, i) for i in np.linspace(0, size, segment_no)]
    B_AB_point_lists = [(i, size) for i in np.linspace(0, size, segment_no)]
    B_AB_point_lists.reverse()
    return A_AB_point_lists, B_AB_point_lists
