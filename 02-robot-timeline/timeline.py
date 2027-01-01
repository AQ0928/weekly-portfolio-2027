# Draw a timeline and a duration chart for the robot annotations.
import json
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# Use the folder that contains this script.
script_path = __file__.replace("\\", "/")
folder = script_path[:script_path.rfind("/") + 1]
with open(folder + "annotations_20.json", encoding="utf-8") as f:
    data = json.load(f)

FPS = 30  # The videos have 30 frames per second.
colors = {"reach": "#0072B2", "grasp": "#E69F00", "move": "#009E73", "place_release": "#CC79A7", "return": "#D55E00"}

episodes = {}
for item in data:
    name = "episode_" + item["video"].split("episode_")[1].replace(".mp4", "")
    episodes[name] = item["subtask"]
names = sorted(episodes)
durations = {label: [] for label in colors}
starts = {}
gap_count = 0

fig, ax = plt.subplots(figsize=(12, 8.5))
print("Active time = total labeled seconds in each episode")
for row, name in enumerate(names):
    segments = episodes[name]
    starts[name] = segments[0]["ranges"][0]["start"] / FPS
    total = 0
    ax.barh(row, 10, color="#F2F2F2", height=0.62, zorder=0)  # Unlabeled background.
    for i, segment in enumerate(segments):
        start = segment["ranges"][0]["start"]
        end = segment["ranges"][0]["end"]
        label = segment["timelinelabels"][0]
        seconds = (end - start + 1) / FPS  # Both start and end frames count.
        durations[label].append(seconds)
        total = total + seconds
        ax.barh(row, seconds, left=start / FPS, color=colors[label], height=0.62, zorder=2)
        if i > 0:
            previous_end = segments[i - 1]["ranges"][0]["end"]
            gap = start - previous_end - 1  # Number of unlabeled frames.
            if gap > 0:
                gap_count = gap_count + 1
                # Triangles make even very short gaps visible.
                ax.plot((previous_end + 1 + gap / 2) / FPS, row + 0.39, "^", color="#333333", markersize=5)
            if gap >= 3:
                ax.barh(row, gap / FPS, left=(previous_end + 1) / FPS, color="none", edgecolor="#666666", height=0.62, zorder=3)
    print(f"{name}: starts {starts[name]:.2f} s | active {total:.2f} s")

ax.set_yticks(range(len(names)), names)
ax.set_ylim(len(names) - 0.4, -0.6)  # First episode at the top.
ax.set_xlim(0, 10)
ax.set_xticks(range(11))
ax.set(xlabel="Time from the start of the video (seconds)", ylabel="Episode")
ax.set_title(f"Robot action timeline: {len(names)} episodes", fontsize=15, pad=45)
handles = [Patch(color=colors[label], label=label) for label in colors]
handles.append(Patch(facecolor="#F2F2F2", edgecolor="#CCCCCC", label="unlabeled"))
handles.append(plt.Line2D([], [], marker="^", color="#333333", linestyle="none", label="gap between actions"))
ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1), ncol=7, frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(folder + "timeline.png", dpi=150)
plt.close(fig)

fig2, ax2 = plt.subplots(figsize=(10, 5.5))
boxes = ax2.boxplot(list(durations.values()), patch_artist=True, widths=0.5, showfliers=False, medianprops={"color": "black"})
means = {}
for position, label in enumerate(colors, start=1):
    boxes["boxes"][position - 1].set_facecolor(colors[label])
    boxes["boxes"][position - 1].set_alpha(0.35)
    for i, value in enumerate(durations[label]):
        ax2.scatter(position + ((i % 5) - 2) * 0.06, value, color=colors[label], s=30, zorder=3)
    means[label] = sum(durations[label]) / len(durations[label])
ax2.set_xticks(range(1, len(colors) + 1), [f"{label}\nmean {means[label]:.2f} s" for label in colors])
ax2.set(ylim=(0, 3), xlabel="Action (20 episodes each)", ylabel="Duration (seconds)")
ax2.set_title("Durations of each robot action (dots) and median (black line)", fontsize=13)
ax2.grid(axis="y", alpha=0.3, zorder=0)
fig2.tight_layout()
fig2.savefig(folder + "durations_boxplot.png", dpi=150)
plt.close(fig2)

for description, name in [("Earliest", min(starts, key=starts.get)), ("Latest", max(starts, key=starts.get))]:
    print(f"{description} start: {name} ({starts[name]:.2f} s)")
print("Gaps between actions:", gap_count)
for label in colors:
    print(f"{label}: mean {means[label]:.2f} s | min {min(durations[label]):.2f} s | max {max(durations[label]):.2f} s")
print("Saved: timeline.png and durations_boxplot.png")
