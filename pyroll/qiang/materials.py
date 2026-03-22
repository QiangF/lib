from pyroll.freiberg_flow_stress import FreibergFlowStressCoefficients
# default unit is SI unit
# 

Steel_54SiCr6 = {
    "material": "54SiCr6",
    # kg
    "density": 7.7e3,
    "specific_heat_capacity": 490,
    "thermal_conductivity": 47,
    # Pa
    "elastic_modulus": 1.2e11,
    "poissons_ratio": 0.3,
    "freiberg_flow_stress_coefficients": FreibergFlowStressCoefficients(
         a=759.285 * 1e6,
         m1=-0.00358,
         m2=0.338339,
         m3=-0.055943,
         m4=0.000104,
         m5=-0.000599,
         m6=0,
         m7=-0.448028,
         m8=0.000198,
         m9=0.356106,
         baseStrain=0.1,
         baseStrainRate=0.1),
}

Steel_54SiCr6_MPa = {
    "material": "54SiCr6",
    # kg
    "density": 7.7e3,
    # "density": 7.7e-9,
    "specific_heat_capacity": 4.9e8,
    "thermal_conductivity": 47,
    # Pa
    "elastic_modulus": 1.2e5,
    "poissons_ratio": 0.3,
    "freiberg_flow_stress_coefficients": FreibergFlowStressCoefficients(
         a=759.285,
         m1=-0.00358,
         m2=0.338339,
         m3=-0.055943,
         m4=0.000104,
         m5=-0.000599,
         m6=0,
         m7=-0.448028,
         m8=0.000198,
         m9=0.356106,
         baseStrain=0.1,
         baseStrainRate=0.1),
}

Steel_100Cr6 = {
    "material": "100Cr6",
    "density": 7.3719e3,  # @1000 °C
    "specific_heat_capacity": 695,  # @ 1000 °C
    "thermal_conductivity": 28.25,  # @ 1000 °C
    "elastic_modulus": 81700.0e6,  # @ 1000 °C
    "poissons_ratio": 0.35,  # @ 1000 °C
    "freiberg_flow_stress_coefficients": FreibergFlowStressCoefficients(
        a=8422.43 * 1e6,
        m1=-0.00361,
        m2=0.36013,
        m3=0,
        m4=0.00367,
        m5=-0.00160,
        m6=0,
        m7=0.32298,
        m8=0.000152,
        m9=0,
        baseStrain=0.1,
        baseStrainRate=0.1,),
}

Steel_11SMn30 = {
    "material": "11SMn30",
    "density": 7.5e3,
    "specific_heat_capacity": 690,
    "thermal_conductivity": 23,
    "elastic_modulus": 120000.0e6,
    "poissons_ratio": 0.29,
    "freiberg_flow_stress_coefficients": FreibergFlowStressCoefficients(
        a=1473.43 * 1e6,
        m1=-0.00239,
        m2=0.22924,
        m3=0.0,
        m4=-0.00870,
        m5=0.00010,
        m6=0,
        m7=-0.44065,
        m8=0.000161,
        m9=0,
        baseStrain=0.01,
        baseStrainRate=0.1),
}


Steel_C45 = {
    'material': 'C45',
    'density': 7.85e3,
    'specific_heat_capacity': 645,
    'thermal_conductivity': 23,
    'elastic_modulus': 120000.e+6,
    'poissons_ratio': 0.3,
    'freiberg_flow_stress_coefficients': FreibergFlowStressCoefficients(
        a=3268.49 * 1e6,
        m1=-0.00267855,
        m2=0.34446,
        m3=0.,
        m4=0.000551814,
        m5=-0.00132042,
        m6=0,
        m7=0.0166334,
        m8=0.000149907,
        m9=0,
        baseStrain=0.1,
        baseStrainRate=0.1),
}

Steel_BST500 = {
    'material': 'BST500',
    'density': 7.5e3,
    'specific_heat_capacity': 690,
    'thermal_conductivity': 23,
    'elastic_modulus': 120000.e+6,
    'poissons_ratio': 0.3,
    'freiberg_flow_stress_coefficients': FreibergFlowStressCoefficients(
        a=4877.12 * 1e6,
        m1=-0.00273339,
        m2=0.302309,
        m3=-0.0407581,
        m4=0.000222222,
        m5=-0.000383134,
        m6=0,
        m7=-0.492672,
        m8=0.000175044,
        m9=-0.0611783,
        baseStrain=0.1,
        baseStrainRate=0.1),
}

Steel_C56D = {
    'material': 'C56D',
    'density': 7.4e3,
    'specific_heat_capacity': 690,
    'thermal_conductivity': 27,
    'elastic_modulus': 120000.e+6,
    'poissons_ratio': 0.3,
    'freiberg_flow_stress_coefficients': FreibergFlowStressCoefficients(
        a=3006.43 * 1e6,
        m1=-0.00324,
        m2=0.03674,
        m3=0,
        m4=-0.02247,
        m5=-0.00021,
        m6=0,
        m7=-0.24543,
        m8=0.000159,
        m9=0,
        baseStrain=0.1,
        baseStrainRate=0.1),
}

TA1_MPa = FreibergFlowStressCoefficients(
    a = 7278.0,
    m1 = -0.00427,
    m2 = 0.70127,
    m4 = 0.04036,
    m5 = -0.00192,
    m7 = -0.12239,
    m8 = 0.000202,
    m3 = 0,
    m6 = 0,
    m9 = 0,
    baseStrain=0.02,
    baseStrainRate=0.05
)

TA1_cold_MPa = FreibergFlowStressCoefficients(
    a = 1159.35,
    m1 = -0.003,
    m2 = 0.27028,
    m4 = 0.00132,
    m5 = 0,
    m7 = 0,
    m8 = 0,
    m3 = 0.04128,
    m6 = 0,
    m9 = 0,
    baseStrain=0.02,
    baseStrainRate=0.05
)


# Fe 0.25, O 0.25
TA2_hot_MPa = FreibergFlowStressCoefficients(
    a = 1170.51,
    m1 = -0.0086,
    m2 = 0.31105,
    m4 = 0.00464,
    m5 = 0.00173,
    m7 = -1.34301,
    m8 = 0.000152,
    m3 = 0,
    m6 = 0,
    m9 = 0,
    baseStrain=0.02,
    baseStrainRate=0.05
)
TA2_cold_MPa = FreibergFlowStressCoefficients(
    a = 1047.6,
    m1 = -0.00284,
    m2 = 0.33957,
    m4 = 0.01926,
    m5 = 0,
    m7 = 0,
    m8 = 0,
    m3 = 0.03764,
    m6 = 0,
    m9 = 0,
    baseStrain=0.02,
    baseStrainRate=0.05
)

TC4_MPa = FreibergFlowStressCoefficients(
    a = 1388.26,
    m1 = -0.00462,
    m2 = 0.09399,
    m4 = -0.00015,
    m5 = -0.00164,
    m7 = 0.30494,
    m8 = 0.000118,
    m3 = 0,
    m6 = 0,
    m9 = 0,
    baseStrain=0.02,
    baseStrainRate=0.05
)
