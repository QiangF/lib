from pyroll.configs import *
pyroll_modules = [m for m in sys.modules if "pyroll" in m]

h0 = 160
billet_property = {
    "temperature": 920 + 273.15,
    "freiberg_flow_stress_coefficients": Steel_54SiCr6_MPa['freiberg_flow_stress_coefficients'],
    "material": "Ti",
    # "density": 4.5e-9,
    "density": 4.5e-3,
    "specific_heat_capacity": 6.9e2,
    "thermal_conductivity": 23
}

convection_c = 30
in_profile = pyroll.core.Profile.box(
    height=h0,
    width=h0,
    corner_radius=3,
    **billet_property
)

# in_profile = pyroll.core.Profile.round(
#     diameter=h0,
# )

lib_path = './pyroll/'
groove_table = os.path.join(lib_path, "qiang/groove_table.org")
stand_table = os.path.join(lib_path, "qiang/rolling_table/stand_table_TC4.org")
# stand_table = os.path.join(lib_path, "qiang/rolling_table/10.org")
# stand_table = os.path.join(lib_path, "qiang/rolling_table/12.org")
stand_table = os.path.join(lib_path, "qiang/rolling_table/7-1.org")
# stand_table = os.path.join(lib_path, "qiang/rolling_table/7-2.org")
stand_table = os.path.join(lib_path, "qiang/rolling_table/cz.org")

position_table = os.path.join(lib_path, "qiang/stand_positions.org")
grooves = parse_groove_table(groove_table)
stands = parse_stand_table(stand_table)
# # m to mm
# stands['vl']=stands['vl'] * 1000
stand_positions = parse_stand_positions(position_table)

reductions = []
lee_cross_sections = []
# reductions.append((1 - rp.draught) * 100)

adjust_dic = {
    24:1,
    32:0.5,
    34:0.36,
    35:1,
}
# adjust_rolling_table(stands, 'roller_speed', adjust_dic)
# adjust_rolling_table(stands, 'coulomb_friction_coefficient', adjust_dic)
# roll_passes = create_roll_pass(stands[0:23], stand_positions, grooves)
# adjust_rolling_table(stands, 'e', adjust_dic)
roll_passes = create_roll_pass(stands[0:], stand_positions, grooves, convection_c)

sequence = pyroll.core.PassSequence(roll_passes)
rps = [s for s in sequence if isinstance(s,pyroll.core.DeformationUnit)]
sequence.solve(in_profile)

# try:
#     sequence.solve(in_profile)
# except Exception as e:
#     print(f"An unexpected error occurred: {e}")

fig, ax, geometry = seq_plotProfile(sequence, 6)
# plt.show()
bbox_inches='tight'
plt.savefig("/tmp/my_tmp/large_spreading.png", dpi=300, pad_inches=0, format = 'png')

# for j in range(len(geometry)):
#     i = np.array(geometry[j])
#     print("{:2} {:6.2f}, {:6.2f}, {:6.2f}, {:6.2f}".format(j + 1, *i))

# check_profile(sequence, -2)
