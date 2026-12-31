"""shot list in beats. The song starts at 2:13 (S0); cuts sit on its real beats. p_ = push into a photo, w_ = the place behind it"""
import json, os
S0 = 132.98; BT = .6037; END = 200.2-S0
L = [('doors', 10), ('glide', 3), ('p_wedding', 2), ('w_garden', 4), ('p_wheel', 2), ('w_wheel', 4), ('w_daisies', 4), ('p_snow', 2), ('w_snow', 5), ('p_deodar', 2), ('w_deodar', 4), ('p_rapids', 2), ('w_river', 5), ('p_boat', 2), ('w_lake', 4), ('p_golden', 2), ('w_golden', 5), ('clips', 7), ('p_temple', 2), ('w_temple', 5), ('p_kayak', 2), ('w_kayak', 4), ('w_dance', 4), ('p_cake', 2), ('w_cake', 4), ('w_lights', 4), ('final', 10)]
def beats():
    b = [x-S0 for x in json.load(open(os.environ['YB']+'/music/beats.json'))['beats'] if x > S0-.1]
    while len(b) < 130: b.append(b[-1]+BT)
    return b
def cuts():
    return {**_cuts(), 'x_heart': (0, 1)}
def _cuts():
    B = beats(); k, o = 0, {}
    for n, c in L: a = round(max(0, B[k]), 3); k += c; o[n] = (a, round(B[k], 3))
    o[n] = (o[n][0], round(END, 3)); return o
if __name__ == '__main__':
    for n, (a, b) in _cuts().items(): print(f'{n:10s} {a:7.2f} {b:7.2f} {b-a:5.2f}')
