# 02 - Robot Action Timeline

## Goal
Visualize when each action happens across 20 robot pick-and-place demonstrations, where actions leave unlabeled gaps, and how long the five actions take. This project builds on [Robot Subtask Labeling](https://github.com/AQ0928/robot-subtask-labeling).

## Data
- Source videos: [lerobot/svla_so101_pickplace](https://huggingface.co/datasets/lerobot/svla_so101_pickplace) (Apache-2.0), first 20 episodes, 30 fps.
- Annotations: the final Label Studio export from [robot-subtask-labeling](https://github.com/AQ0928/robot-subtask-labeling), with 100 segments across `reach`, `grasp`, `move`, `place_release`, and `return`.
- Start and end frames are both included: duration in seconds = (end - start + 1) / 30.

## How to run
On Windows, open PowerShell or Command Prompt:

```text
py -3.13 -m pip install matplotlib
cd 02-robot-timeline
py -3.13 timeline.py
```

The script reads `annotations_20.json` from its own folder and saves both charts there. On macOS or Linux, use `python3` instead of `py -3.13`.

## Results
![Timeline of all 20 episodes](timeline.png)

Each row is one episode. Light gray marks unlabeled frames, including time before and after the task. Small triangles directly below the bars mark gaps between actions; gaps of 3 or more frames also have a thin gray outline.

![Distribution of action durations](durations_boxplot.png)

Each dot is one episode. The black line inside each box is the median, and the box covers the middle 50% of durations.

## Observations
- **Start times vary.** The first labeled action starts between 0.43 s (`episode_000003`) and 3.00 s (`episode_000000`); apart from `episode_000000`, all 19 episodes start within 1.60 s.
- **Reach is the longest and least stable action.** `reach` has the longest mean duration (1.90 s) and `place_release` the shortest (0.37 s). `reach` is the longest action in 18 of 20 episodes and also has the widest spread in absolute time: 1.43–2.63 s (range 1.20 s, standard deviation 0.30 s, the highest of the five actions). My interpretation: locating and approaching the object is the least consistent phase, so it may be where the system has the most room to improve. Relative to its mean, however, `reach` varies less than the short `grasp` and `place_release` actions, so more episodes would be needed to confirm this.
- **Action transitions are almost continuous.** Only 6 of 80 transitions leave a gap, across 4 episodes. Five of these gaps are 1–2 frames; the largest is 8 frames (about 0.27 s), between `reach` and `grasp` in `episode_000018`.
- **Total labeled time is consistent.** Each episode has 5.00 s (`episode_000009`, `episode_000011`) to 6.53 s (`episode_000001`) of labeled time. Across all 20 episodes, the total is 110.60 s, and `reach` accounts for 38.03 s (34.4%).

## Limitations
- The charts describe annotations for 20 episodes; they do not verify the actions against the original videos.
- The script sums the durations of labeled segments. Four adjacent pairs share one boundary frame, so each of those shared frames is counted twice, consistent with the original analysis.

## Files
- `timeline.py`: reads the annotations, creates both charts, and prints a summary.
- `annotations_20.json`: copy of the final annotations from the original project.
- `timeline.png`: timeline of all 20 episodes.
- `durations_boxplot.png`: comparison of durations across the five actions.
