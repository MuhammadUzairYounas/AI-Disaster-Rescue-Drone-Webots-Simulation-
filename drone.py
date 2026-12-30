"""Rescue drone: autonomous area scan, red-shirt victim detection, live dashboard."""
import json, math, os
import numpy as np
from controller import Robot

ALT, SIZE, LANE = 8.0, 11.0, 4.4          # height (m), half area, lane spacing
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "output")
os.makedirs(OUT, exist_ok=True)

robot = Robot()
step = int(robot.getBasicTimeStep())
def dev(n):
    d = robot.getDevice(n); d.enable(step); return d
imu, gps, gyro, cam = dev("inertial unit"), dev("gps"), dev("gyro"), dev("camera")
cam_pitch, cam_roll = robot.getDevice("camera pitch"), robot.getDevice("camera roll")
props = [robot.getDevice(n + " propeller") for n in ("front left", "front right", "rear left", "rear right")]
for p in props:
    p.setPosition(float("inf")); p.setVelocity(1)

def clamp(v, lo, hi): return max(lo, min(hi, v))

# zig-zag route covering the whole area
route = []
for k, y in enumerate(np.arange(-SIZE + 1.5, SIZE, LANE).tolist() + [SIZE - 1]):
    xs = (-SIZE, SIZE) if k % 2 == 0 else (SIZE, -SIZE)
    route += [(xs[0], y), (xs[1], y)]

victims, trail = [], []
state, wp, hover, tick, last = "Taking off", 0, 0.0, 0, None
vx = vy = 0.0

def look(x, y, alt):
    """Find red blobs in the downward camera and convert them to ground positions."""
    w, h = cam.getWidth(), cam.getHeight()
    img = np.frombuffer(cam.getImage(), np.uint8).reshape(h, w, 4).astype(float)
    mask = (img[:, :, 2] > 60) & (img[:, :, 2] > 3 * img[:, :, 1]) & (img[:, :, 2] > 3 * img[:, :, 0])
    focal = (w / 2) / math.tan(cam.getFov() / 2)
    yaw = imu.getRollPitchYaw()[2]
    ys, xs = np.nonzero(mask)
    while len(xs) > 25:
        near = (abs(xs - xs[0]) < 40) & (abs(ys - ys[0]) < 40)   # one person
        u, v, n = xs[near].mean(), ys[near].mean(), near.sum()
        cut = xs[near].min() < 2 or xs[near].max() > w - 3 or ys[near].min() < 2 or ys[near].max() > h - 3
        xs, ys = xs[~near], ys[~near]
        if n <= 25 or cut: continue
        depth = alt - 0.3
        fwd, left = (h / 2 - v) * depth / focal, (w / 2 - u) * depth / focal
        px = x + fwd * math.cos(yaw) - left * math.sin(yaw)
        py = y + fwd * math.sin(yaw) + left * math.cos(yaw)
        for q in victims:
            if math.hypot(q["x"] - px, q["y"] - py) < 2.5:
                q["hits"] += 1
                q["x"] += (px - q["x"]) / q["hits"]; q["y"] += (py - q["y"]) / q["hits"]
                if q["hits"] == 5:
                    q["id"] = f"V{sum(1 for o in victims if o['id']) + 1}"
                    cam.saveImage(os.path.join(OUT, q["id"] + ".jpg"), 90)
                    print(f"VICTIM {q['id']} at x={q['x']:.1f}, y={q['y']:.1f}")
                break
        else:
            victims.append({"x": px, "y": py, "hits": 1, "id": "", "time": int(robot.getTime())})

def report():
    data = {"state": state, "time": int(robot.getTime()), "progress": int(100 * wp / len(route)),
            "victims": [v for v in victims if v["id"]], "trail": trail, "size": SIZE + 2}
    with open(os.path.join(OUT, "dashboard.html"), "w", encoding="utf-8") as f:
        f.write(PAGE.replace("__DATA__", json.dumps(data)))

PAGE = """<!doctype html><meta charset="utf-8"><title>Drone Rescue Command</title>
<style>body{margin:0;background:#0b1220;color:#e5e7eb;font-family:Segoe UI,Arial;padding:22px}
.row{display:flex;gap:18px;flex-wrap:wrap}.c{background:#172033;border-radius:12px;padding:12px 22px}.c b{display:block;font-size:24px;color:#38bdf8}
canvas{background:#14301f;border-radius:12px;width:min(600px,100%);height:auto}.v{background:#172033;border-left:5px solid #ef4444;border-radius:10px;padding:10px;width:240px}
.v img{width:100%;border-radius:8px}</style>
<h1>&#128641; Drone Rescue Command Center</h1><div class="row" id="cards"></div><br>
<div class="row"><canvas id="m" width="600" height="600"></canvas><div class="row" id="list" style="max-width:540px;align-content:flex-start"></div></div>
<script>const d=__DATA__,S=600/(2*d.size),X=x=>(x+d.size)*S,Y=y=>(d.size-y)*S;
cards.innerHTML=[["Status",d.state],["Victims",d.victims.length],["Area scanned",d.progress+"%"],["Flight time",d.time+" s"]].map(c=>`<div class=c>${c[0]}<b>${c[1]}</b></div>`).join("");
const g=m.getContext("2d");g.strokeStyle="#1f4d33";for(let i=0;i<=600;i+=50){g.beginPath();g.moveTo(i,0);g.lineTo(i,600);g.moveTo(0,i);g.lineTo(600,i);g.stroke()}
g.fillStyle="#374151";g.fillRect(0,Y(1.5),600,3*S);g.fillRect(X(-1.5),0,3*S,600);
g.strokeStyle="#38bdf8";g.lineWidth=3;g.beginPath();d.trail.forEach((p,i)=>g[i?"lineTo":"moveTo"](X(p[0]),Y(p[1])));g.stroke();
const dot=(x,y,c,r)=>{g.fillStyle=c;g.beginPath();g.arc(X(x),Y(y),r,0,7);g.fill()};
d.victims.forEach(v=>{dot(v.x,v.y,"#ef4444",11);g.fillStyle="#fff";g.font="bold 16px Arial";g.fillText(v.id,X(v.x)+13,Y(v.y)+5)});
if(d.trail.length){const p=d.trail[d.trail.length-1];dot(p[0],p[1],"#facc15",9)}
list.innerHTML=d.victims.map(v=>`<div class=v><b>${v.id}: Injured, needs rescue</b><br>x=${v.x.toFixed(1)} m, y=${v.y.toFixed(1)} m<br>Found at ${v.time} s<img src="${v.id}.jpg"></div>`).join("")||"Searching for victims...";
if(d.state!="Mission complete")setTimeout(()=>location.reload(),4000);</script>"""

while robot.step(step) != -1:
    t = robot.getTime()
    roll, pitch, yaw = imu.getRollPitchYaw()
    x, y, alt = gps.getValues()
    wx, wy, wz = gyro.getValues()
    if t < 1 or math.isnan(x): continue
    dt = step / 1000
    if last: vx, vy = (x - last[0]) / dt, (y - last[1]) / dt
    last = (x, y)
    cam_roll.setPosition(clamp(-roll, -0.4, 0.4))
    cam_pitch.setPosition(clamp(1.5708 - pitch, 0, 1.69))

    target, height = (0.0, 0.0), ALT
    if state == "Taking off":
        if alt > ALT - 0.6: state = "Scanning"
    elif state == "Scanning":
        target = route[wp]
        if math.hypot(target[0] - x, target[1] - y) < 0.7:
            wp += 1
            if wp == len(route): state, wp = "Returning", len(route)
    if state in ("Landing", "Mission complete"): height = 0.0
    if state == "Returning" and math.hypot(x, y) < 0.8: state = "Landing"

    # steer toward the target (at most 2 m ahead keeps the drone gentle)
    dx, dy = (target[0] - x, target[1] - y) if state != "Taking off" else (-x, -y)
    dist = math.hypot(dx, dy)
    if dist > 2: dx, dy = dx * 2 / dist, dy * 2 / dist
    ex, ey = dx * math.cos(yaw) + dy * math.sin(yaw), -dx * math.sin(yaw) + dy * math.cos(yaw)
    fv, lv = vx * math.cos(yaw) + vy * math.sin(yaw), -vx * math.sin(yaw) + vy * math.cos(yaw)
    pitch_cmd = -clamp(1.2 * ex - 1.6 * fv, -2.0, 2.0)
    roll_cmd = clamp(1.0 * ey - 1.4 * lv, -1.2, 1.2)
    yaw_cmd = clamp(-1.0 * math.atan2(math.sin(yaw), math.cos(yaw)) - 0.8 * wz, -1.0, 1.0)

    roll_in = 50 * clamp(roll, -1, 1) + wx + roll_cmd
    pitch_in = 30 * clamp(pitch, -1, 1) + wy + pitch_cmd
    lift = 68.5 + 3.0 * clamp(height - alt + 0.6, -1, 1) ** 3
    speeds = (lift - roll_in + pitch_in - yaw_cmd, -(lift + roll_in + pitch_in + yaw_cmd),
              -(lift - roll_in - pitch_in + yaw_cmd), lift + roll_in - pitch_in - yaw_cmd)
    if state == "Landing" and alt < 0.35: state = "Mission complete"
    if state == "Mission complete": speeds = (0, 0, 0, 0)
    for p, s in zip(props, speeds): p.setVelocity(s)

    tick += 1
    if tick % 20 == 0 and state == "Scanning" and abs(roll) < .25 and abs(pitch) < .25: look(x, y, alt)
    if tick % 250 == 0 or (state == "Mission complete"):
        trail.append([round(x, 1), round(y, 1)])
        report()
        if state == "Mission complete": break
print("Mission complete. Open output/dashboard.html")
