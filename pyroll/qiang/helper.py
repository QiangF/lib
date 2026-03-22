import numpy as np

import scipy.interpolate as interpolate
from scipy.interpolate import InterpolatedUnivariateSpline

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.animation as animation

import pyroll.core as pr
from pyroll.from_dict import from_dict as pr_from_dict

from .unitConversion import to_convert, convert_SI

import os
module_path = os.path.abspath(__file__)
module_dir = os.path.dirname(module_path)

plot_settings = {

    'in_label': 'in_profile',
    'out_label': 'out_profile',

    'in_color': 'red',
    'out_color': 'blue',
    'tool_color': 'grey',
    'alpha': 0.5,

    # bar-plot
    'kind': 'barh',
    'rot': 0,
    'width': 0.9,
    'inch_cm': 2.54
    }

cm = 1/2.54

# 16:9

pic = {
#      'vpos_empty' : 0.0,
#      'hpos_empty' : 0.0,
       'vpos_empty' : 3.6,
       'hpos_empty' : 1.0,
       'vpos': 5.86,
       'hpos1': 1.33,
       'hpos2': 18.5,
       'height': 9.0,
       'width': 17.0,
#      'height_max': 19.05,
#      'width_max': 33.87,
       'height_max': 13.5,
       'width_max': 32.0
}

pic = {key : value*cm for key, value in pic.items()}

tab = {'vpos1': 4.41,
       'vpos2': 14.15,
       'hpos': pic['hpos1'],
       'height1': 9.35,
       'height2': 2.,
       'width': 32.0}

tab = {key : value*cm for key, value in tab.items()}
tab['hpos'] = pic['hpos1']

def getProfileData(DB, profile_id):

    geometry_types = [
                    'diameter',
                    'height',
                    'width', 
                    'side',
                    'corner_radius'
                    ]

    ProfileDB = DB.set_index('ID')

    profile_type = (ProfileDB
                    .query('ID == @profile_id')
                    .filter(['profile_type'])
                    .to_dict('index')[profile_id]
                    )

    geometry_data = (ProfileDB
                    .query('ID == @profile_id')
                    .dropna(axis=1, how='all')
                    .filter(geometry_types)
                    .to_dict('index')[profile_id]
                    )

    return profile_type, geometry_data

def createProfile(parameters):

    profile_type = parameters.pop('profile_type')

    match profile_type:
        case 'square':
            profile = pr.Profile.square(**parameters)
        case 'round':
            profile = pr.Profile.round(**parameters)
        case 'box':
            profile = pr.Profile.box(**parameters)
        case 'hex':
            profile = pr.Profile.hexagon(**parameters)
        case _:
            print('profile_type {} not implemented!').format(profile_type)

    return profile

def setupStandDefinition(Sequence, rollDB, COULOMB_FRICTION, dimension_ctrl, solve_data):
    
    for roll_name in Sequence:
    
        PassData = rollDB[roll_name]
    
        rollpass_type = PassData.pop('type')
        nominal_diameter = PassData.pop('nominal_diameter')
        
        roll = {
            '__ctor__': 'Roll',
            'groove': pr.create_groove_by_type_name(**PassData),
            'nominal_diameter': nominal_diameter,
            }
        
        roller = {
            '__ctor__': rollpass_type,
            'label': roll_name,
            'roll': roll,
            }
    
        try:
            PassSequence.append(pr_from_dict(roller, {}))
        except:
            PassSequence = [pr_from_dict(roller, {})]
    
    for n, Stand in enumerate(PassSequence):
        if solve_data['solve_type'] in ['given_RPM']:
            RPM = solve_data['RPM']
            Stand.roll.rotational_frequency = RPM[n]

        if solve_data['solve_type'] in ['given_vel']:
            vel = solve_data['v_target']
            Stand.velocity = vel[n]
            
        Stand.coulomb_friction_coefficient = COULOMB_FRICTION[n]
    
        if Stand.__str__().startswith('TwoRollPass'):
            try:
                StandCounter += 1
            except:
                StandCounter = 1
    
            Stand.gap = dimension_ctrl[n]
            Stand.orientation = 'v' if StandCounter%2 == 0 else 'h'
    
        elif Stand.__str__().startswith('ThreeRollPass'):
            try:
                KocksCounter += 1
            except:
                KocksCounter = 1
    
            Stand.inscribed_circle_diameter = dimension_ctrl[n]
            Stand.orientation = 'AntiY' if KocksCounter%2 == 0 else 'Y'

    return PassSequence
    
def setupStandDefinition_V(Sequence, rollDB, COULOMB_FRICTION, dimension_ctrl, solve_data):
    
    for roll_name in Sequence:
    
        PassData = rollDB[roll_name]
    
        rollpass_type = PassData.pop('type')
        nominal_diameter = PassData.pop('nominal_diameter')
        
        roll = {
            '__ctor__': 'Roll',
            'groove': pr.create_groove_by_type_name(**PassData),
            'nominal_diameter': nominal_diameter,
            }
        
        roller = {
            '__ctor__': rollpass_type,
            'label': roll_name,
            'roll': roll,
            }
    
        try:
            PassSequence.append(pr_from_dict(roller, {}))
        except:
            PassSequence = [pr_from_dict(roller, {})]
    
    for n, Stand in enumerate(PassSequence):

        if solve_data['solve_type'] in ['given_RPM']:
            RPM = solve_data['RPM']
            Stand.roll.rotational_frequency = RPM[n]

        if solve_data['solve_type'] in ['given_vel']:
            vel = solve_data['v_target']
            Stand.velocity = vel[n]
            
        Stand.coulomb_friction_coefficient = COULOMB_FRICTION[n]
    
        if Stand.__str__().startswith('TwoRollPass'):
            try:
                StandCounter += 1
            except:
                StandCounter = 1
    
            Stand.gap = dimension_ctrl[n]
            Stand.orientation = 'h' if StandCounter%2 == 0 else 'v'
    
        elif Stand.__str__().startswith('ThreeRollPass'):
            try:
                KocksCounter += 1
            except:
                KocksCounter = 1
    
            Stand.inscribed_circle_diameter = dimension_ctrl[n]
            Stand.orientation = 'AntiY' if KocksCounter%2 == 0 else 'Y'

    return PassSequence

def addTransports(PassSequence, transport_lengths, thermal_properties):

    Transports = [pr.Transport(label='Transport_{}'.format(n),
                               length=length,
                               **thermal_properties, ) for n, length in enumerate(transport_lengths, 1)]
    
    PassIndexes = [n for n, _ in enumerate(np.empty_like(PassSequence))]
    TranspIndexes = [i+len(PassIndexes) for i in PassIndexes]
    
    NewIndexes = list(sum(zip(PassIndexes, TranspIndexes), ()))[:-1]
    
    PassSequence += Transports
    
    return [PassSequence[i] for i in NewIndexes]

def solveSequence(sequence, in_profile, solve_data):

    match solve_data['solve_type']:
        case 'forward':
            print(solve_data['solve_type'])
            sequence.solve_velocities_forward(in_profile=in_profile,
                                             initial_speed=solve_data['v_target'])
        case 'backward':
            print(solve_data['solve_type'])
            sequence.solve_velocities_backward(in_profile=in_profile,
                                        final_speed=solve_data['v_target'],
                                        final_cross_section_area=sequence[-1].usable_cross_section.area)
        case 'backward-tension':
            print(solve_data['solve_type'])
            sequence.solve_interstand_tensions_with_given_velocity_ratios(in_profile=in_profile,
                                        final_speed=solve_data['v_target'], velocity_ratios=solve_data['velocity_ratios'])
        case 'given_RPM' | 'given_vel':
            print(solve_data['solve_type'])
            sequence.solve(in_profile)

        case _:
            print('Strategy {} not implemented'.format(solve_data['solve_type']))

def createRollDB(DB):
    
    # DB[[
    #     'r1', 'r2', 'r3',
    #     'depth', 'usable_width', 'ground_width',
    #     'nominal_diameter',
    #     'pad'
    #    ]]

    RollDB = (DB
              .set_index('label')
              .to_dict('index')
             )
    
    # remove NaN-entries
    for key, dic in RollDB.items():
        RollDB[key] = {k: dic[k] for k in dic if type(dic[k]) is str or not np.isnan(dic[k])}

    return RollDB

def createRollDB_PG(pad = 0):
    df = pd.read_csv(os.path.join(module_dir, "groove_table.org"), delimiter = "|", skipinitialspace = True, comment = "*")
    # df.fillna(0, inplace = True)
    df.columns = df.columns.str.replace(' ', '')
    df.set_index('groove', inplace=True)
    df.index = df.index.str.strip()

    RollDB = {}
    # PG groove variables are messed up
    varname = {
        'A': 'ground_width',
        'a': 'usable_width',
        'h': 'depth',
        # 'r': 'r1',
        # 'R': 'r2',
        # 'R1': 'r3',
    }

    for index, row in df.iterrows():
        # remove NaN-entries
        for key, dic in row.items():
            RollDB[index] = {k: dic[k] for k in dic if type(dic[k]) is str or not np.isnan(dic[k])}
            RollDB[index]['pad'] = pad
    return RollDB

def modify_df(df, ):

    df['Source'] = 'PyRolL'
    df['StandPos'] = df.index + 1
    
    df['roll_entry_angle'] *= -1 # negative entry_angle is unintuitive...
              
## prepare conturs for plotting...

    results = [
        'in_profile_cross_section',
        'out_profile_cross_section',
        'in_profile_lendl_section',
        'out_profile_lendl_section',
        'usable_cross_section',
        'displaced_cross_section',
        'reappearing_cross_section',
        'in_profile_equivalent_rectangle',
        'out_profile_equivalent_rectangle',
        ]
    
    for result in results:

        df.loc[df['orientation']=='AntiY', result+'_y'] *= -1
        
        swap_x = df.loc[df['orientation']=='v', result+'_x'].copy().values
        swap_y = df.loc[df['orientation']=='v', result+'_y'].copy().values
        
        df.loc[df['orientation']=='v', result+'_x'] = -1 * swap_y
        df.loc[df['orientation']=='v', result+'_y'] = swap_x

## prepare conturs for plotting...
    
    for unit, entry_list in to_convert.items():
        for entry in entry_list:

            if entry in df.columns:
                if unit == 'temperature':
                    df[entry] -= convert_SI[unit]
                elif unit == 'angle':
                    df[entry] = np.degrees(df[entry])                   
                else:
                    df[entry] /= convert_SI[unit]

    return df

def animateSequence(df, limit, plot_settings, size):
    
    fig = plt.figure(figsize=(size, size))
    
    ax = plt.axes(xlim=(-limit, limit), ylim=(-limit, limit))
    ax.set_aspect('equal')
    
    section1, = ax.plot([], [], ':', c=plot_settings['tool_color'], lw=1)
    section2, = ax.plot([], [], lw=1, c=plot_settings['in_color'], label=plot_settings['in_label'])
    section3, = ax.plot([], [], lw=1, c=plot_settings['out_color'], label=plot_settings['out_label'])
    
    dfPyRolL = df.query("Source == 'PyRolL'")
    
    def update(frame):
        
        ax.set_title(u"Standposition = {}".format(dfPyRolL.label[frame]))
        
        section1.set_xdata(dfPyRolL.technologically_orientated_contour_lines_x[frame])
        section1.set_ydata(dfPyRolL.technologically_orientated_contour_lines_y[frame])
    
        section2.set_xdata(dfPyRolL.in_profile_cross_section_x[frame])
        section2.set_ydata(dfPyRolL.in_profile_cross_section_y[frame])
    
        section3.set_xdata(dfPyRolL.out_profile_cross_section_x[frame])
        section3.set_ydata(dfPyRolL.out_profile_cross_section_y[frame])
        
        return()
    
    ani = animation.FuncAnimation(fig=fig, func=update, frames=len(df['StandPos'].unique()), interval=500)
    plt.legend()
    plt.close()

    return ani

def axplot(dfplot, idx, prop, kind, ax, rot, width, annotate):

    if kind in ['bar', 'barh']:
        plot_opts = {'kind': kind, 'ax': ax, 'rot': rot, 'width': width}

    elif kind == 'line':
        plot_opts = {'kind': kind, 'ax': ax, 'rot': rot}


    dfplot.set_index(idx)[prop].plot(**plot_opts)

    if isinstance(prop, list):
        prop = prop[0]
        title = annotate[prop]['title']
        xlabel = annotate[prop]['unit']
        multi = True
    else:
        title = prop
        xlabel = annotate[prop]['unit']
        multi = False

    for container in ax.containers:
        ax.bar_label(container,
                     fmt=annotate[prop]['fmt'],
                     label_type=annotate[prop]['label'],
                     color=annotate[prop]['font_color'],
                     fontsize=7 if multi else 9)

    ax.set_title(title)

    if kind in ['bar', 'barh']:

        ax.set_xlabel(xlabel)
        ax.set_ylabel(None)
        ax.invert_yaxis()

    elif kind == 'line':

        ax.set_xlabel(None)
        ax.set_ylabel(None)

def comparisonBarPlot(df, comp_results, kind, rot, width, annotations):

    fig, axes = plt.subplots(
                            nrows=1, ncols=len(comp_results),
                            sharey=True,
                            layout="constrained",
                            )

    for n, comp_results_to_plot in enumerate(comp_results):

        axplot(df.query("Source =='PyRolL'"), 'label', comp_results_to_plot, kind, axes[n], rot, width, annotations)

def comparisonPlot(df, comp_results, limit, filled=False, eq_rec=False):
    
    for pos in df['StandPos'].unique():
        
        fig, ((ax1), (ax4)) = plt.subplots(
                                            nrows=1, ncols=2,
#                                            layout="constrained"
                                            )

        slide_label = df.query("Source == 'PyRolL' & StandPos == @pos")['label'].values[0]
    
        x_in = df.query("Source == 'PyRolL' & StandPos == @pos")[comp_results[0]+'_x'].explode()
        y_in = df.query("Source == 'PyRolL' & StandPos == @pos")[comp_results[0]+'_y'].explode()
        
        x_out = df.query("Source == 'PyRolL' & StandPos == @pos")[comp_results[1]+'_x'].explode()
        y_out = df.query("Source == 'PyRolL' & StandPos == @pos")[comp_results[1]+'_y'].explode()
    
        x_roll = df.query("Source == 'PyRolL' & StandPos == @pos").technologically_orientated_contour_lines_x.explode()
        y_roll = df.query("Source == 'PyRolL' & StandPos == @pos").technologically_orientated_contour_lines_y.explode()

        x_in_eq = df.query("Source == 'PyRolL' & StandPos == @pos").in_profile_equivalent_rectangle_x.explode()
        y_in_eq = df.query("Source == 'PyRolL' & StandPos == @pos").in_profile_equivalent_rectangle_y.explode()
 
        x_out_eq = df.query("Source == 'PyRolL' & StandPos == @pos").out_profile_equivalent_rectangle_x.explode()
        y_out_eq = df.query("Source == 'PyRolL' & StandPos == @pos").out_profile_equivalent_rectangle_y.explode()

        if comp_results[0].startswith('usable'):
            color=plot_settings['tool_color']
            label='usable'
        else:
            color=plot_settings['in_color']
            label=plot_settings['in_label']
        
        if filled:
            ax1.fill(x_in, y_in, color=color, label=label)
            ax1.fill(x_out, y_out, color=plot_settings['out_color'], alpha=plot_settings['alpha'], label=plot_settings['out_label'])
            ax1.plot(x_roll, y_roll, ':', color=plot_settings['tool_color'])
            ax4.fill(x_in, y_in, color=color, label=plot_settings['in_label'])
            ax4.fill(x_out, y_out, color=plot_settings['out_color'], alpha=plot_settings['alpha'], label=plot_settings['out_label'])

        else:
            ax1.plot(x_in, y_in, color=plot_settings['in_color'], label=plot_settings['in_label'])
            ax1.plot(x_out, y_out, color=plot_settings['out_color'], label=plot_settings['out_label'])
            ax1.plot(x_roll, y_roll, ':', color=plot_settings['tool_color'])
            ax4.plot(x_in, y_in, color=plot_settings['in_color'], label=plot_settings['in_label'])
            ax4.plot(x_out, y_out, color=plot_settings['out_color'], label=plot_settings['out_label'])
        
        if eq_rec:
            ax1.plot(x_in_eq, y_in_eq, ':', color=plot_settings['in_color'], label=plot_settings['in_label'])
            ax1.plot(x_out_eq, y_out_eq, ':', color=plot_settings['out_color'], label=plot_settings['out_label'])
            ax4.plot(x_in_eq, y_in_eq, ':', color=plot_settings['in_color'], label=plot_settings['in_label'])
            ax4.plot(x_out_eq, y_out_eq, ':', color=plot_settings['out_color'], label=plot_settings['out_label'])

        ax1.set_xlim(-limit, limit)
        ax1.set_ylim(-limit, limit)
        ax1.text(0.05, 0.95, slide_label, transform=ax1.transAxes)
        ax1.legend(title=comp_results[2])
        
        ax1.set_aspect('equal')
        ax4.set_aspect('equal')

def comparisonPlot_polar(df, comp_results, rmax):
    
    for pos in df['StandPos'].unique():
    
        fig = plt.figure(
#                        layout="constrained"
                        )
    
        ax1 = fig.add_subplot(121, projection='polar')
    
        ax4 = fig.add_subplot(122)

        slide_label = df.query("Source == 'PyRolL' & StandPos == @pos")['label'].values[0]
    
        radius, theta = df.query("Source == 'PyRolL' & StandPos == @pos")[comp_results].explode()

# workaround for refinement

        x, y = radius * np.cos(theta), radius * np.sin(theta)

        okay = np.where(np.abs(np.diff(x)) + np.abs(np.diff(y)) > 0)
        x = np.r_[x[okay], x[-1], x[0]]
        y = np.r_[y[okay], y[-1], y[0]]

        tck, u = interpolate.splprep([x,y], k=1, s=0)
        
        unew = np.linspace(0,1.0,720)
        out = interpolate.splev(unew, tck)

        polar_ = out[0] + out[1] * 1.0j
    
        polarconv = lambda z: np.array([np.abs(z), np.angle(z)])[:, np.argsort(np.angle(z))]
    
        polar_ = polarconv(polar_)

        theta = polar_[1]
        radius = polar_[0]

# workaround for refinement
        
        ax1.plot(theta, radius, c=plot_settings['out_color'])
        ax1.set_rmax(rmax)
    
        ax4.plot(theta, radius, c=plot_settings['out_color'])
    
        ax4.set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi], labels=['180', '270', '0', '90', '180'])

def contactAreaPlot(df, comp_results, limit):
    
    for pos in df['StandPos'].unique():
    
        fig = plt.figure(
    #                    layout="constrained"
                        )
    
        ax1 = fig.add_subplot(121, projection='3d')
    
        ax4 = fig.add_subplot(122)

        slide_label = df.query("Source == 'PyRolL' & StandPos == @pos")['label'].values[0]
        
        dftmp = df.loc[(df['Source'] == 'PyRolL') & (df['StandPos'] == pos)]
    
        zouhar_coords = np.array([
            [-dftmp.out_profile_width[pos - 1] / 2., 0],
            [-dftmp.out_profile_width[pos - 1] / 2, dftmp.roll_contact_length[pos - 1] * dftmp.zouhar_contact_c2[pos - 1]],
            [-dftmp.zouhar_contact_in_width[pos - 1] *  dftmp.zouhar_contact_c1[pos - 1] / 2, dftmp.roll_contact_length[pos - 1]],
            [ dftmp.zouhar_contact_in_width[pos - 1] *  dftmp.zouhar_contact_c1[pos - 1] / 2, dftmp.roll_contact_length[pos - 1]],
            [ dftmp.out_profile_width[pos - 1] / 2, dftmp.roll_contact_length[pos - 1] * dftmp.zouhar_contact_c2[pos - 1]],
            [ dftmp.out_profile_width[pos - 1] / 2, 0],
            [-dftmp.out_profile_width[pos - 1] / 2, 0]
                        ])
    
        x_in = df.query("Source == 'PyRolL' & StandPos == @pos").in_profile_cross_section_x.explode()
        y_in = df.query("Source == 'PyRolL' & StandPos == @pos").in_profile_cross_section_y.explode()
        
        x_out = df.query("Source == 'PyRolL' & StandPos == @pos").out_profile_cross_section_x.explode()
        y_out = df.query("Source == 'PyRolL' & StandPos == @pos").out_profile_cross_section_y.explode()
    
        ax1.set_xlim(-110, 110)
        ax1.set_ylim(0, 120)
        ax1.set_zlim(-110, 110)
        ax1.set_aspect('equal')
    
        ax1.plot(zouhar_coords[:,0], zouhar_coords[:,1])
        
        ax1.plot(
                x_in,
                np.zeros_like(x_in),
                y_in,
                color=plot_settings['in_color'], label=plot_settings['in_label'])
    
        ax1.plot(
                x_out,
                np.zeros_like(x_out),
                y_out,
                color=plot_settings['out_color'], label=plot_settings['out_label'])
        
        ax4.set_xlim(-limit, limit)
        ax4.set_ylim(-limit, limit)
        ax4.set_aspect('equal')
        
        ax4.plot(x_in,
                 y_in,
                 ':', color=plot_settings['in_color'], label=plot_settings['in_label'])
        ax4.plot(x_out,
                 y_out,
                 ':', color=plot_settings['out_color'], label=plot_settings['out_label'])
    
        ax4.fill(zouhar_coords[:,0], zouhar_coords[:,1], alpha=0.5)
        
        ax4.text(0.05, 0.95, slide_label, transform=ax4.transAxes)
        ax4.legend()

def tablePlot(df):
    
    df_table = df[[
                    'StandPos',
                    'StandPos_line',
                    'label',
                    'roll_nominal_diameter',
                    'roll_working_diameter',
                    'coulomb_friction_coefficient',
                    'GT',
                    'DT',
                    'dim_ctrl_type',
                    'dim_ctrl',
                    'out_profile_cross_section_area',
                    'reduction',
                    'elongation',
                    'spread',
                    'roll_entry_angle',
                    'gear_levels',
                    'motor_rpms',
                    'velocity'
                    ]].copy().astype(str)
    
    df_table.update(df_table[['motor_rpms', 'out_profile_cross_section_area']].map(lambda x: f' {float(x):.0f} '))
    
    df_table.update(df_table[[
                            'roll_nominal_diameter',
                            'roll_working_diameter',
     #                       'DT',
     #                       'GT',
                            'dim_ctrl',
                            'reduction',
                            'roll_entry_angle',
                            ]].map(lambda x: f' {float(x):.1f} '))
    
    df_table.update(df_table[['coulomb_friction_coefficient', 'elongation', 'spread', 'DT', 'GT', 'velocity']].map(lambda x: f' {float(x):.2f} '))
    
    df_table.update(df_table[['dim_ctrl_type', 'label']].map('  {:s}  '.format))
    
    fig, ax = plt.subplots(
                           layout="constrained"
                          )
    
    better_labels = {
                    'StandPos': 'Pass',
                    'StandPos_line': 'Stand',
                    'label': 'Label',
                    'roll_nominal_diameter': 'Roll-Ø',
                    'roll_working_diameter': 'Working-Ø',
                    'coulomb_friction_coefficient' : 'µ',
                    'GT': 'H',
                    'DT': 'W',
                    'roll_entry_angle': 'Entry angle',
                    'dim_ctrl': '',
                    'dim_ctrl_type': '',
                    'out_profile_cross_section_area': 'Area',
                    'reduction': 'Reduction',
                    'elongation': 'Elongation',
                    'spread': 'Spread',
                    'gear_levels': 'Gear',
                    'motor_rpms': 'Motor RPM',
                    'velocity': 'Velocity',
                    }
    
    ax.axis('off')
    
    for key in df_table.keys():
        if key in better_labels:
            df_table = df_table.rename(columns={key: better_labels[key]})
    
    tab2plot = ax.table(cellText=df_table.values,
                        colLabels=df_table.keys(),
                        loc='center').auto_set_column_width(col=list(range(len(df_table.columns))))
