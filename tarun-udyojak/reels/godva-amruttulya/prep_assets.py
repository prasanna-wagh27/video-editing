"""brand assets: pack photos (from the client's site) -> pouch fronts, client logo -> cut-out + outline. run: python3 prep_assets.py <folder with downloads>"""
import sys, numpy as np, cv2
S = sys.argv[1]+'/'
def logo():
    g = cv2.imread(S+'manashanti-logo.jpg'); m = (cv2.cvtColor(g, cv2.COLOR_BGR2HSV)[..., 1] > 45).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea); x, y, w, h = cv2.boundingRect(c)
    k = np.zeros(m.shape, np.uint8); cv2.drawContours(k, [c], -1, 255, -1); k = cv2.GaussianBlur(cv2.erode(k, np.ones((3, 3), np.uint8)), (0, 0), .8); rg = cv2.resize(np.dstack([g, k])[y:y+h, x:x+w], None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC); cv2.imwrite('assets/manashanti_logo.png', rg)
    q = cv2.approxPolyDP(c, 1.2, True)[:, 0].astype(float); q[:, 0] = (q[:, 0]-x-w/2)/w; q[:, 1] = (y+h/2-q[:, 1])/w; np.save('assets/logo_outline.npy', q); print('logo', rg.shape, len(q), h/w)
def pack(n, out, fix):
    a = cv2.imread(S+f'pk_{n}.png', cv2.IMREAD_UNCHANGED); al = a[..., 3]; row = al[260]; xs = np.where(row > 250)[0]; ys = np.where((al[:, 768] > 250))[0]; print(n, xs.min(), xs.max(), ys.min(), ys.max()); a = a[ys.min():ys.max()+1, xs.min():xs.max()+1].copy(); H, W = a.shape[:2]
    for x0, x1, y0 in fix:
        for y in range(y0, H): a[y, x0:x1] = a[max(0, 2*y0-y), x0:x1]
    a[..., 3] = 255; cv2.imwrite('assets/'+out, a)
if __name__ == '__main__': logo(); pack('6', 'pack_cardamom.png', [(0,118,960),(620,726,990)]); pack('5', 'pack_basundi.png', [(0,112,960),(588,702,960)]); pack('4-1', 'pack_rose.png', [(0,112,880),(540,702,985)])
