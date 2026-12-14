<h1 align="center">WHITEOUT &nbsp; / &nbsp; DOWNFALL</h1>

<p align="center"><strong>A brick-built Star Wars fan film made with Python and OpenGL</strong><br>
Episode I &nbsp; · &nbsp; The Frozen Pass &nbsp; · &nbsp; 1 min 57 s &nbsp; · &nbsp; 3,510 frames</p>

<a href="https://github.com/OzAILabs/Whiteout-Downfall/releases/tag/v2.1.0"><img src="docs/title.jpg" width="100%" alt="The Whiteout Downfall title assembled from 173 gold bricks against the stars"></a>

<p align="center">
  <a href="https://github.com/OzAILabs/Whiteout-Downfall/releases/download/v2.1.0/Whiteout-Final.mp4"><strong>Download HD</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/OzAILabs/Whiteout-Downfall/releases/download/v2.1.0/Whiteout-Final-4K.mp4"><strong>Download 4K</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/OzAILabs/Whiteout-Downfall/releases/download/v2.1.0/Whiteout-Final-Opening.mp4">Opening sequence</a> &nbsp; · &nbsp;
  <a href="docs/Astra-6.3-QUACK.jpg">YouTube thumbnail</a> &nbsp; · &nbsp;
  <a href="https://github.com/OzAILabs/Whiteout-Downfall/releases/download/v1.0.0/Inside-Whiteout.html">Interactive walkthrough</a>
</p>

The last Rebel transport waits on Kestra. Two rescue pilots turn back for a convoy in the frozen pass. They have used their cables to lift stranded ships out of the ice. Now they have to bring a giant down.

![Two speeders peel away from a snowbound AT-AT with their cables wrapped around its legs](docs/hero.jpg)

A gray 2×4 plate tumbles out of the sky and clicks into the snow. Twenty-four seconds later, it carries the weight of an AT-AT. Keep an eye on that plate when the walker comes apart.

**[Version 2.1](https://github.com/OzAILabs/Whiteout-Downfall/releases/tag/v2.1.0)** pairs the Star Wars opening music with a revised crawl. At 0:32 the camera starts to tilt toward Kestra. The last words keep receding against the stars and disappear before the planet enters the frame.

The [previous extended cut](https://github.com/OzAILabs/Whiteout-Downfall/releases/tag/v2.0.0) features the original overture, *The Last Transport*. The repository also includes a 36 MB playback copy of the [original 73-second cut](film/Whiteout-Downfall.mp4). The [first release](https://github.com/OzAILabs/Whiteout-Downfall/releases/tag/v1.0.0) has the original HD and 4K exports. Download **Inside-Whiteout.html** and open it in a browser to scrub the opening shot and inspect the renderer. It works offline.

[Render it yourself](#render-it-yourself) · [How the film works](#how-the-film-works) · [Find a shot](#find-a-shot) · [A 15-minute film](#a-15-minute-film)

## Render it yourself

The production ran on Windows with Python 3.11, an NVIDIA RTX PRO 5000 Laptop GPU and FFmpeg. You need a graphics driver that supports **OpenGL 4.3** and an **FFmpeg** build with the **libx264** encoder on your PATH. Python installs the remaining dependencies from [requirements.txt](requirements.txt). The models, sound generators and shaders are here in the project. Blender and AI model downloads are unnecessary.

In PowerShell, after signing in to GitHub with an account that can read this repository, run

```powershell
git clone https://github.com/OzAILabs/Whiteout-Downfall.git
Set-Location Whiteout-Downfall
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe render.py --width 1260 --samples 4 --preview 58.30
```

Open **`look/58.30.png`**. You just rendered the cable shot above. You can jump directly to a moment because the code can calculate the scene at any time.

### Rebuild the v2.1 music edit

The release MP4s include the music. To render that edit yourself, supply the same recording as a local file. The standalone MP3 is excluded from Git. These commands assume it sits one folder above the checkout.

```powershell
.\.venv\Scripts\python.exe feature.py --draft --opening-music "..\Star Wars.mp3" --out Preview.mp4
.\.venv\Scripts\python.exe feature.py --opening-music "..\Star Wars.mp3" --out Master.mp4
```

The edit depends on the timing of that specific recording. Without `--opening-music`, the renderer uses the original synthesized overture and the corrected crawl. You can rebuild that version entirely from the checkout.

| What to make | PowerShell command | Result |
| --- | --- | --- |
| Extended draft | `.\.venv\Scripts\python.exe feature.py --draft` | `Kestra-draft.mp4` at 1344 × 576 |
| Extended master | `.\.venv\Scripts\python.exe feature.py` | `Kestra-rebuilt.mp4` at 3840 × 1646 |
| Original draft | `.\.venv\Scripts\python.exe whiteout.py --draft` | `Downfall-draft.mp4` at 1344 × 576 |
| Original master | `.\.venv\Scripts\python.exe whiteout.py` | `Downfall-rebuilt.mp4` at 3840 × 1646 |
| Music and effects from code | `.\.venv\Scripts\python.exe whiteout.py --rescore --audio-only` | `look/Final-mix.wav` and refreshed stems |
| Six seconds of silent picture | `.\.venv\Scripts\python.exe render.py --start 58 --end 64 --width 1344 --samples 5 --fps 30 --out fall.mp4` | `fall.mp4` |

The default export mixes the two supplied FLAC stems. Add `--rescore` to regenerate them from code, including after you change animation timing. This rewrites both stems in `look/`. Use `--out take-two.mp4` with `whiteout.py` for another take. The lower-level `render.py` overwrites its output, so give experiments a fresh name.

<details>
<summary><strong>Setup help and a quick verification</strong></summary>

- If `py` is unavailable, use `python --version` to confirm Python 3.11 and substitute `python` for `py -3.11`.
- If the renderer cannot create an OpenGL context, check that the graphics driver exposes OpenGL 4.3 in the current session. The preview command above exercises the actual shaders.
- Run `ffmpeg -hide_banner -encoders | Select-String libx264` to check the video encoder. FFmpeg is separate from the Python packages.
- The extended draft has 3,510 frames. The original has 2,190. Both run at 30 fps with stereo audio. The full-quality render uses more samples. Drivers and encoder builds can change individual pixels and file sizes.
- For the original release, a fresh GitHub clone completed `python whiteout.py --draft --rescore` with the pinned dependencies installed.

</details>

## The opening sequence

| A message in the stars | Sunrise over Kestra |
| --- | --- |
| ![Yellow text moving into the distance](docs/crawl.jpg) | ![Ice planet, moon and the rising sun](docs/kestra.jpg) |

The title starts as a grid of letter shapes. [prologue.py](prologue.py) fills each letter with rectangular pieces from the walker's brick library. Each piece tumbles in from a different starting point. At the end of the fanfare the whole title recedes.

For the story text, [orbit.glsl](orbit.glsl) maps the lettering onto a tilted plane. The stud pattern fades with distance so the letters stay readable. The production uses Franklin Gothic Medium from Windows. The script also supports Arial Bold and DejaVu Sans Bold, or set `WHITEOUT_FONT` to the path of a local TrueType font. Alternative fonts can change spacing.

The camera tilts down across the stars. The crawl and starfield use the same viewing ray. That keeps the lettering on its plane in space as the camera turns. The renderer calculates where each ray meets the planet, then combines layers of noise for the surface, ridges and clouds. The cloud cover brightens into the first close-up of the falling brick.

In the [v2.1 music edit](recut_opening.py), a crossfade from 26.28 to 27.18 seconds joins the opening brass to a later passage. The phrase at 1:23 in the recording lands at 0:34.10 in the film. The music fades into the wind as the first plate comes into view. The brick sounds and the battle mix carry over.

For the original score, [The Last Transport](overture.py) brings back the brass phrase at sunrise. [feature.py](feature.py) overlaps the wind sounds with the assembly mix and shifts the chapter markers by 44 seconds.

Preview individual shots in extended film time with

```powershell
.\.venv\Scripts\python.exe prologue.py --width 1260 --preview 2.64 14.3 32.5 33.8 34.6 35.2 38.2 44.4
```

Edit `STORY` in `prologue.py` to rewrite the crawl. Run `python overture.py` after a music change to refresh the cached opening cue. The first extended render creates it automatically.

## How the film works

**Timing convention** · The walkthrough, sample commands using `render.py`, and shot guide below use the original 73-second timeline. Add 44 seconds to find a shot in the extended edition. The cable launch moves from 00:51.50 to 01:35.50.

Imagine dragging a cube across a Blender viewport. Under your mouse, three numbers change. They record the cube's position in the scene. In this project, a Python function changes those numbers directly. Replace the cube with a brick, give it a destination and a deadline, and you have the beginning of the movie.

### 1. Build a single brick

One unit in this world is the spacing between two neighboring studs. **X** runs along the walker, **Y** crosses its body and **Z** points up.

The first foot begins at `(8, -5, 0)`. The plate sits one unit to the side and 0.29 units above that origin. Add the two positions and its center ends up at **(8, −6, 0.29)**.

The first iteration of [the foot-building loop](bricks.py#L146) boils down to this call, with the variables filled in.

```python
b((0, -1, 0.29), 4, 2, 0.68, slate, 1, fine=True)
```

The first three numbers describe the local position. Next come width, depth and height. The last arguments specify the gray plastic, studs and finer geometry.

| The opening plate as triangles | The same plate through the camera |
| --- | --- |
| ![Wireframe of the first plate](docs/wire.webp) | ![Shaded eight-stud plate above snow](docs/plate.webp) |

A rectangle can be split along its diagonal into two triangles. A plain box needs twelve. This plate needs **1,988**. Most of the extra geometry goes into round studs, beveled edges and tubes underneath. Those tiny bevels create the narrow streaks of sunlight that make the plastic convincing.

[The shape library](bricks.py#L31) saves each mesh, the collection of triangles defining a shape. When another brick has the same shape, the program can reuse that mesh with a different location, orientation or color. Graphics programmers call this **instancing**.

### 2. Let repetition do the work

<p align="center"><img src="docs/foot.gif" width="574" alt="A foot assembles from plates, rings, wedge tiles and toe pads"></p>

A loop builds four legs at four different positions. Another loop puts 16 teeth around a joint. Divide a full turn by 16 and each successive tooth sits 22.5 degrees farther around the ring.

```python
# A simplified example of arranging the teeth on a circular joint
for tooth in range(16):
    angle = 2 * pi * tooth / 16
    x = radius * cos(angle)
    z = radius * sin(angle)
```

The sine and cosine turn an angle into two coordinates. Change the radius and the whole pattern expands. Change the number of teeth and their spacing follows.

The finished walker uses **201 distinct meshes** across **2,714 individually timed pieces**. Together they account for **573,136 triangles** before any snow, mountains or aircraft enter the picture.

![The open frame shows braces, rails and orange-banded power banks before the outer armor arrives](docs/inside.jpg)

At 17.61 seconds, a tracking shot passes the open frame. The braces, rails and orange-banded cylinders stay inside after the armor closes. Building them gave the camera something worth seeing during those two seconds.

### 3. Start with the finished walker and work backward

The most useful trick in the opening is knowing exactly where every part belongs **before** anything starts moving.

[The assembly schedule](staging.py#L60) gives every piece a final position, an arrival time, a flight duration, a starting offset, an arc and a spin. These are the actual first seven arrival times, in seconds.

```python
at[:7] = [1.49, 2.46, 3.08, 3.54, 3.88, 4.16, 4.56]
```

There is almost a second between the first two clicks. Soon whole rows of plates are arriving together. Each group has its own rhythm so the camera can pause on a knee or an exposed deck.

For a moving brick, `frac` is the fraction of its flight still to go. It falls from one to zero. Here is the idea behind [the motion calculation](staging.py#L120), simplified to one piece.

```python
travel = frac ** 1.69
position = destination + offset * travel + arc * sin(pi * travel)
```

The exponent slows the approach. The sine term bends the route and vanishes at both ends. The real function also adds vertical lift and eases the rotation back to its final angle. When the remaining fraction reaches zero, the brick lands exactly at its destination.

Try frame index 30 in [the offline walkthrough](docs/Inside-Whiteout.html). One second into the film, the center is at approximately `(6.68, -4.98, 3.62)`. At frame 45, it has settled on the snow.

### 4. Teach 2,714 parts to walk together

Picture yourself stepping onto a stair. Once your hip and foot are in place, the fixed lengths of your thigh and shin constrain where your knee can go. The three joints form a triangle. The law of cosines gives the bend angle.

This is **inverse kinematics**. [The rig](staging.py#L166) chooses the foot position first and solves for the leg angles. All the bricks attached to a given segment share that segment's movement. During the planted part of a step, the body travels over the stationary foot. The other legs begin their steps at different times.

| A banking pass | The first cable unspools |
| --- | --- |
| ![A speeder banking under pursuit](docs/flyby.jpg) | ![A speeder and its deployed cable](docs/cable.jpg) |

The geometry also guided the directing. In an early pass, a wing cut through a leg. Checking the clearance led to a nearly vertical bank. The first view of the cable launch hid the hook behind the speeder, so the camera moved behind the reel.

### 5. Make the fall feel heavy

[The cables](downfall.py#L73) follow guides attached to the moving shins. As each speeder circles, the free end of its cable leaves the last point of contact and stretches toward the reel. Small waves travel along the slack until the line pulls tight.

<p align="center"><img src="docs/fall.gif" width="574" alt="The walker's legs seize, the knees fold and the entire machine rolls onto its side"></p>

The fall is choreographed. The gait slows, a foot attempts one more step, the knees fold and the body tips around the outer edge of the feet. The rotation accelerates into the snow. A smaller rebound dies away after impact. Holding one wide shot lets the viewer see the cause and effect.

![The speeders clear a fireball while the walker breaks into its original bricks](docs/final.jpg)

When the hull ruptures, [the breakup code](fracture.py#L79) hands each part its own velocity and spin. The basic vertical motion is a familiar physics equation.

```python
height = starting_height + vertical_speed * time - 0.5 * gravity * time**2
```

The code also estimates when each piece will hit the ground, how much energy survives a bounce and which face it will settle on. Large deck panels and small pins travel differently. The first plate gets a deliberately directed landing.

### 6. Turn geometry into a photograph

At **58.30 seconds**, the renderer has enough information to generate this view. The intermediate images below come from the actual renderer. Depth and surface directions have been mapped to visible colors.

| What the GPU records | What it reveals |
| --- | --- |
| ![Unlit base colors](docs/color.webp) | **Base color.** The camera projects 3D points onto the screen. Rasterization works out which pixels each triangle covers. These are the visible surfaces before lighting. |
| ![Distance from the camera shown as shades of gray](docs/depth.webp) | **Depth.** Bright areas are close. Dark areas are far away. When two surfaces cover the same pixel, the nearer one wins. Distance also controls haze and focus. |
| ![Surface normals mapped to RGB](docs/normals.webp) | **Normals.** Think of a small arrow pointing out from each surface. The colors encode its direction. Watch the color change around the knee rings. |
| ![Lit walker with highlights and shadows](docs/light.webp) | **Lighting.** The surface direction tells the shader how much sunlight reaches it. A second view from the sun helps determine which surfaces lie in shadow. |
| ![Finished frame with the speeders and walker](docs/final-frame.webp) | **Final picture.** Blowing snow, glow, lens blur, color grading and a little grain bring the layers together. |

A **shader** is a small program running on the graphics card. [ModernGL](render.py) lets Python send the geometry to OpenGL. [surface.glsl](surface.glsl) handles the scene and lighting, [weather.glsl](weather.glsl) draws the airborne effects, and [finish.glsl](finish.glsl) gives the image its final look.

### 7. Repeat 2,190 times

A movie is a sequence of still pictures. At 30 frames per second, frame index 1,749 corresponds to 58.30 seconds. The essential loop in [render.py](render.py#L199) looks like this in pseudocode.

```python
for frame in range(73 * 30):
    time = frame / 30
    picture = render_scene_at(time)
    send_to_ffmpeg(picture)
```

The 4K master averages **24 samples per frame**. Each sample shifts the view slightly and samples a nearby instant. This smooths edges and gives fast motion a natural blur. Across the movie that comes to **52,560 sampled views**.

Each frame has 6,320,640 pixels. Storing all the finished RGB frames uncompressed would take about 41.5 GB. Python streams them directly into FFmpeg, which encodes H.264 video. The released 4K MP4 is about 576 MB. The picture render took about four minutes on the production machine.

### 8. Write the music and effects as code

Sound is a changing pressure wave. A speaker can reproduce it from a sequence of numbers. This expression generates the shape of a pure 440 Hz concert A.

```python
wave = np.sin(2 * np.pi * 440 * time)
```

[The score](soundstage.py) combines frequencies into virtual instruments, shapes how each note starts and fades, and adds small tuning differences between players. Strings and brass build toward a 150 BPM chase. The arrangement leaves space for the walker to hit the ground.

[The effects mix](mix.py) reads the same assembly schedule as the picture. A brick's arrival triggers a short plastic click. Screen position helps place sounds between the left and right speakers. The two 24-bit, 48 kHz stereo stems in [look/](look/) start at zero and sum to the final mix at unity gain. The standalone soundtrack has its own listening level.

## Find a shot

| Film time | What happens | Where to experiment |
| --- | --- | --- |
| 00:00 | First brick in flight | [Part geometry](bricks.py) and [arrival times](staging.py#L60) |
| 00:11.44 | Knee gears and pin | [Leg construction](bricks.py#L146) |
| 00:16.72 | Open chassis | [Internal frame](bricks.py) |
| 00:24.80 | Visor and first steps | [Rig and camera](staging.py) |
| 00:29.50 | Air battle | [Ships](squadrons.py), [flight paths](action.py) and [effects](weather.py) |
| 00:51.50 | Cable launch | [Orbit and cable guides](downfall.py) |
| 00:58.13 | The fall | [Pivot and recoil](staging.py#L156) |
| 01:05.50 | Final pass | [Attack cues](action.py) and [debris](fracture.py) |
| 01:10.07 | One last brick | [Returning plate](fracture.py) |

**Timing tip.** An earlier expansion of the brick assembly added eight seconds. The preview command uses film time. Many later animation and sound cues use an internal clock eight seconds earlier. For instance, `SLAM = 53.64` becomes 61.64 seconds in the movie. Check [chapters.txt](chapters.txt) when changing the edit.

## A 15-minute film

A longer story could follow a recovery crew racing to clear a stranded convoy before nightfall. The crew has one working tow line. Using it to save a transport means giving up their best chance of stopping the approaching walkers. That choice gives the cable sequence a reason to matter.

The practical first step would be a **one-minute pilot**. Block out the rescue in wide shots, cut a low-resolution draft to a temporary score, then add close-ups where the audience needs to understand the crew's decision. At 30 fps, fifteen minutes means **27,000 finished frames**. Giving each shot its own camera, time range and output file would let an editor change one landing without rendering the entire film again.

Other experiments worth trying with the same code

- **A formation of 100 walkers.** Reuse the meshes, offset the gait for each walker and simplify distant models. Start with three and measure GPU time before scaling up.
- **A different camera cut.** Follow a speeder through the cables or keep the camera at snow level. The underlying motion can stay the same.
- **A night battle.** Lower the sky illumination and let engines, cockpit lights and flashes reveal the silhouettes.
- **A 20,000-piece build.** Replace broad panels with smaller assemblies. Give the frame, wiring and armor separate moments in the edit.
- **An interactive camera.** Send the renderer's output to a window and let the viewer orbit, pause and step through the scene.
- **A playable rescue mission.** Add pilot controls, collision checks and a timed escort objective around the existing ships and snowfield.

| The opening | The last click |
| --- | --- |
| ![The first gray plate on the snow](docs/first.jpg) | ![The gray plate resting in the snow with the burning wreck behind it](docs/return.jpg) |

*An independent fan production. The custom digital bricks were designed for animation. Physical assembly has not been tested. This project is unaffiliated with the LEGO Group or Lucasfilm.*
