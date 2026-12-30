# AI Disaster Rescue Drone (Webots)

## Project Team

| **Project Leaders** | **Roll No.** |
|---|---|
| Muhammad Uzair Younas | F23BARIN1E02056 |
| Abdul Rafay Zia | F23BARIN1E02091 |

### Participants

| **Name** | **Roll No.** |
|---|---|
| Absham | F23BARIN1E0283 |
| Syed Zain | F23BARIN1E0287 |
| Hassan Nisar Rao | F23BARIN1E0297 |

---

## Overview

AI Disaster Rescue Drone is a simulation-based disaster-area search and rescue project developed in **Webots**. The simulated drone autonomously takes off, follows a zig-zag flight route to scan the disaster area, searches its downward-facing camera image for red-coloured regions, estimates possible victim ground positions, and returns to its starting area for landing.

During the mission, the controller generates a simple HTML command dashboard containing mission status, scan progress, flight time, the drone's recorded path, and confirmed detections. Images associated with confirmed detections are saved in the output folder.

> **Detection note:** The current implementation uses colour segmentation (red-pixel detection), not a trained machine-learning or deep-learning model. A red-coloured region is treated as a possible victim indicator; this is a simulation prototype and not a validated real-world rescue system.

## Project Structure

```text
drone_project/
├── controllers/
│   └── drone/
│       └── drone.py          # Drone flight, scanning, detection and dashboard logic
├── worlds/
│   └── drone_disaster.wbt   # Disaster-area simulation world
├── requirements.txt         # Python dependency list
└── output/                  # Generated automatically when the controller runs
    ├── dashboard.html       # Mission dashboard
    └── V1.jpg, V2.jpg, ...  # Images saved for confirmed detections
```

## Technologies and Components

- **Webots R2025a** — robot and disaster-environment simulation.
- **Python** — drone controller and mission logic.
- **NumPy** — camera image processing and numerical operations.
- **DJI Mavic 2 Pro Webots model** — simulated aerial robot.
- **Camera** — downward-facing visual input used for colour-based detection.
- **IMU, GPS and gyroscope** — orientation, position and angular-rate feedback used by the controller.
- **HTML, CSS and JavaScript** — generated mission dashboard.

The world includes a simulated disaster environment with buildings, roads, vehicles, debris-like objects and pedestrian models. Red-shirt pedestrian models are used as victim targets for the current colour-based detector.

## Main Features

1. **Autonomous take-off:** The drone climbs to its target altitude of approximately 8 metres.
2. **Zig-zag area scanning:** A sequence of waypoints guides the drone across the search area.
3. **Camera-based victim indication:** The controller looks for sufficiently large red regions in camera frames.
4. **Ground-position estimation:** Detected image regions are projected to approximate ground coordinates using camera geometry and the drone's altitude and yaw.
5. **Repeated-hit confirmation:** Nearby detections are accumulated; a detection is assigned an ID after five hits.
6. **Return and landing:** After completing the waypoint route, the drone returns toward its starting position and lands.
7. **Live mission dashboard:** An HTML report is periodically refreshed with mission state, scan progress, flight time, path and confirmed detections.
8. **Detection snapshots:** The camera saves an image for each confirmed victim ID.

## Requirements

- Webots **R2025a** (the world file uses the R2025a Webots format and external PROTO resources).
- Python 3 compatible with the installed Webots Python controller API.
- NumPy.

## Installation

1. Install Webots R2025a from the official Cyberbotics website.
2. Extract or clone this project so that the `drone_project` directory remains intact.
3. Open a terminal in the `drone_project` directory.
4. Install the Python dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. If Webots is configured to use a separate Python interpreter, install NumPy in that same interpreter.

## Running the Simulation

1. Start Webots.
2. Select **File → Open World**.
3. Open `worlds/drone_disaster.wbt` from the `drone_project` directory.
4. Confirm that the Mavic 2 Pro robot is assigned to the `drone` controller (the supplied world already sets this controller name).
5. Press the **Run** button in Webots.
6. Allow the drone to take off and execute its scanning route. The simulation may take some time because the drone visits the route's waypoints sequentially.
7. When the controller has generated the dashboard, open `drone_project/output/dashboard.html` in a web browser. Refreshing is normally handled by the dashboard while the mission is active.

## Output

The controller creates the `output` directory automatically. It can contain:

- `dashboard.html` — mission dashboard with current state, number of confirmed victims, scan progress, flight time and a 2D path display.
- `V1.jpg`, `V2.jpg`, and subsequent files — camera snapshots saved when detections reach the five-hit confirmation threshold.

The dashboard is generated during the simulation. If the output folder or dashboard does not appear, check the Webots console for Python controller errors and confirm that NumPy is installed in Webots' Python environment.

## How the Controller Works

1. The controller enables the drone's inertial unit, GPS, gyroscope and camera devices.
2. It creates a zig-zag list of target coordinates over the search area.
3. It uses IMU and GPS feedback to control roll, pitch, yaw and altitude while moving between waypoints.
4. During stable scanning, it processes camera frames and creates a mask for pixels where the red channel is substantially stronger than the green and blue channels.
5. It groups nearby red pixels into candidate regions and estimates their ground coordinates.
6. It merges repeated detections that occur close to previously observed candidates. After five hits, it assigns a victim ID and saves a camera image.
7. It records the drone's path and periodically writes updated data into the HTML dashboard.
8. Once the route is complete, it returns to the launch area and lands.

## Current Scope and Limitations

- Victim indication is based on **red colour segmentation**. It does not identify people semantically and can be affected by other red objects, lighting, camera angle and occlusion.
- The estimated victim coordinates are approximate simulation coordinates, not verified GPS rescue coordinates.
- The dashboard is a locally generated HTML file; the supplied project does not include a networked web server or remote-control interface.
- The current controller does not implement a trained YOLO/CNN model, thermal imaging, two-way communication with a real drone, or real-world flight safety mechanisms.
- The project is intended for simulation and academic demonstration only.

## Future Improvements

- Replace colour segmentation with a properly trained and evaluated human/victim detection model.
- Improve detection robustness under varying illumination, partial visibility and occlusion.
- Add obstacle-aware route planning and more advanced mapping.
- Improve coordinate calibration and detection confidence reporting.
- Add a dedicated web server and remote monitoring, if required by the project scope.
- Evaluate the system across multiple simulated disaster scenarios.

## Acknowledgement

This project uses Webots and its available robot, environment and object models. External PROTO resources are referenced from the Cyberbotics Webots R2025a project repository.

---

**Project:** AI Disaster Rescue Drone (Webots)  
**Project Leaders:** Abdul Rafay Zia and Uzair Younas
