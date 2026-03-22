import numpy as np
import re
import math
import string
import subprocess
import os
import glob
import sys
import pdb

def mydump(data,name,protocol = 2):
  '''
  Dumps an object to file using ``pickle``.

  :param data: list of object to dump.
  :type data: any
  :param name: file name or path to file.
  :type name: string

  .. note:: This function allows clean array pickling whereas standard ``pickle.dump`` will rais
e an error if ``array.array`` are in the pickled object (which is the case of all objects in Aba
py).
  '''
  import pickle
  f = open(name,'wb')
  pickle.dump(data,f,protocol)
  f.close()

def myload(name):
  '''
  Loads back pickled object list.
  :param name: file name or path to file.
  :type name: string
  :rtype: unpickled object
  .. note:: This function allows clean array unpickling whereas standard ``pickle.load`` will ra
ise an error if ``array.array`` are in the pickled object (which is the case of all objects in A
bapy).
  '''
  import pickle
  f = open(name, 'rb')
  out = pickle.load(f, encoding='iso-8859-1')
  f.close()
  return out

def check_or_create_dir(sample_file_path):
    import os
    if not os.path.exists(sample_file_path):
        os.makedirs(sample_file_path)

def find_area(points):
  area = 0
  for i in range(len(points) - 1):
    p1 = points[i]
    p2 = points[i + 1]
    area += abs(p1[0] - p2[0]) * abs(p1[1] + p2[1])/2.0
  return area
