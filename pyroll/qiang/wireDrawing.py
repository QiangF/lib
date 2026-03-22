import numpy as np

def reduction_ratio(d_in, d_out):
    area_in = np.pi * (d_in/2)**2
    area_out = np.pi * (d_out/2)**2
    return (area_in - area_out)/area_in

def reduction_to_strain(r):
    return np.log(1/(1 - r))
    
def area_to_d(area):
    return np.sqrt(area/np.pi) * 2

def d_from_strain(d0, s):
    # s = np.log((d0/d)**2)
    d = d0/np.exp(s/2)
    return d

d0 = 7.6
d1 = 1.2

true_strain = np.log((d0/d1)**2)
final_reduction = 0.04
anneal_strain = 0.25


with open('/tmp/my_cache/拉拔工艺.org', 'w') as f:
    output = []
    draw_n = 9
    dd = [d0, ]
    output.append("#+caption: 等应变低速拉拔")
    output.append('#+attr_odt: :style "GriddedTable"')
    output.append("|序号|进线/mm|出线/mm|变形量/%|速度/（m/s）|退火|")
    d_last_anneal = d0
    s = (true_strain - reduction_to_strain(final_reduction))/draw_n
    for i in range(1, draw_n + 2):
        if i > draw_n:
            d = d1
        else:
            d = d_from_strain(dd[-1], s)
        dd.append(d)
        reduction = reduction_ratio(dd[-2], d)
        speed = 1 + ((0.4 - reduction)/0.1) * 2
        speed = '{:.1f}±{:.1f}'.format(speed, speed * 0.1)
        if np.log(d_last_anneal/d) > anneal_strain and i < draw_n:
            anneal_T = '800℃ 1h'
            d_last_anneal = d
        else:
            anneal_T = ' '
        output.append('| {} | {:.1f} | {:.1f} | {:.2f} | {} | {} | '.format(i,
                                                          dd[-2],
                                                          d,
                                                          reduction_ratio(dd[-2], d),
                                                          speed,
                                                          anneal_T))

    output.append('\n' * 2)
    draw_n = 14
    dd = [d0, ]
    output.append("#+caption: 等应变高速拉拔")
    output.append('#+attr_odt: :style "GriddedTable"')
    output.append("|序号|进线/mm|出线/mm|变形量/%|速度/（m/s）|退火|")
    d_last_anneal = d0
    s = (true_strain - reduction_to_strain(final_reduction))/draw_n
    for i in range(1, draw_n + 2):
        if i > draw_n:
            d = d1
        else:
            d = d_from_strain(dd[-1], s)
        dd.append(d)
        reduction = reduction_ratio(dd[-2], d)
        speed = 1 + ((0.4 - reduction)/0.1) * 2
        speed = '{:.1f}±{:.1f}'.format(speed, speed * 0.1)
        if np.log(d_last_anneal/d) > anneal_strain and i < draw_n:
            anneal_T = '800℃ 1h'
            d_last_anneal = d
        else:
            anneal_T = ' '
        output.append('| {} | {:.1f} | {:.1f} | {:.2f} | {} | {} | '.format(i,
                                                          dd[-2],
                                                          d,
                                                          reduction_ratio(dd[-2], d),
                                                          speed,
                                                          anneal_T))

    output.append('\n' * 2)
    dd = [d0, ]
    output.append("#+caption: 变应变拉拔")
    output.append('#+attr_odt: :style "GriddedTable"')
    output.append("|序号|进线/mm|出线/mm|变形量/%|速度/（m/s）|退火|")
    i = 1
    d_last_anneal = d0
    s = 0.35
    s_reduction = 0.95
    i = 1
    while True:
        i += 1
        s *= s_reduction
        d = d_from_strain(dd[-1], s)
        if d  <=  d1:
            d = d1
            flag = True
        dd.append(d)
        print('d is {} dd-2 {} s {}'.format(d, dd[-2], s))
        reduction = reduction_ratio(dd[-2], d)
        speed = 1 + ((0.4 - reduction)/0.1) * 2
        speed = '{:.1f}±{:.1f}'.format(speed, speed * 0.1)
        if np.log(d_last_anneal/d) > anneal_strain and i < draw_n:
            anneal_T = '800℃ 1h'
            d_last_anneal = d
        else:
            anneal_T = ' '
        output.append('| {} | {:.1f} | {:.1f} | {:.2f} | {} | {} | '.format(i,
                                                          dd[-2],
                                                          d,
                                                          reduction_ratio(dd[-2], d),
                                                          speed,
                                                          anneal_T))
        if d == d1:
            break

    f.write('\n'.join(output) + '\n')
