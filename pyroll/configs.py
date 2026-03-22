import sys, os, shutil, importlib
sys.dont_write_bytecode = True
import numpy as np

import pandas as pd
pd.set_option("display.max.columns", None)
pd.set_option("display.max.rows", None)
pd.options.display.float_format = '{:.5f}'.format
from warnings import simplefilter
# performance warning fragmented df
simplefilter(action="ignore", category=pd.errors.PerformanceWarning)

import matplotlib as mpl
import matplotlib.pyplot as plt
mpl.rcParams['figure.max_open_warning'] = 50
# plt.style.use('basic.mplstyle')

import pyroll.core
# use g-mm-ms unit
pyroll.core.Config.PREFERRED_PLOTTING_BACKEND = pyroll.core.PlottingBackend.MATPLOTLIB
pyroll.core.Config.DEFAULT_MAX_ITERATION_COUNT = 2
pyroll.core.Config.STEFAN_BOLTZMANN_CONSTANT = 5.670374419e-11
pyroll.core.Config.STANDARD_GRAVITY= 9.80665e-3

import pyroll.pillar_model
import pyroll.freiberg_flow_stress
from pyroll.freiberg_flow_stress import FreibergFlowStressCoefficients
#import pyroll.wusatowski_spreading
import pyroll.marini_spreading
import pyroll.lendl_equivalent_method
import pyroll.lippmann_mahrenholz_force_torque
import pyroll.zouhar_contact
import pyroll.integral_thermal
from pyroll.export import to_pandas as pr_to_pandas
from shapely.affinity import rotate, translate

if 'qiang' in sys.modules:
    importlib.reload(qiang)
else:
    from pyroll import qiang

from pyroll.qiang.utils import *
from pyroll.qiang.rolling_table import *
from pyroll.qiang.materials import *
from pyroll.qiang.unitConversion import convert_SI
from pyroll.qiang.annotations import annotations
import pyroll.qiang.helper as helper
