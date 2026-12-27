import math
def hv(a,b):
    """great-circle km between (lat,lon) points"""
    p=math.pi/180; x=math.sin((b[0]-a[0])*p/2)**2+math.cos(a[0]*p)*math.cos(b[0]*p)*math.sin((b[1]-a[1])*p/2)**2
    return 12742*math.asin(math.sqrt(x))
