# Contributing

New artworks are welcome, and so are fixes to the engine.

## Adding an artwork

1. Copy the daisy. Name the folder with underscores, and write dashes in the command:

   ```sh
   cp -r src/art_ascii/artworks/daisy src/art_ascii/artworks/my_artwork
   uv run art-ascii my-artwork still
   ```

2. Work on the still first. It takes seconds, so it is the quickest way to get the shapes,
   the light and the colors right.

3. Add the movement. `clouds(time)` returns the points at that moment. Every artwork
   loops, so the last moment has to be equal to the first: use whole turns of `np.sin` and
   `np.cos`, or have everything leave before the end. `pytest` compares the two.

   Frames are drawn in several processes, so pass `Scene` functions defined with `def` at the
   top level of a file, not lambdas.

4. Add it to the gallery. Keep the image under 4 MB, and put it in the README table with your
   name below. Each row fits three artworks. If the last one is full, add a row for the
   images and another below it for the names.

   ```sh
   uv run art-ascii my-artwork gallery
   cp output/my-artwork/gallery.webp gallery/my-artwork.webp
   ```

5. Run the checks and open a pull request. Say what the artwork shows.

   ```sh
   uv run ruff check
   uv run ruff format --check
   uv run pyright
   uv run pytest
   ```

## Good to know

**Coordinates.** x goes right, y goes up and z comes toward the viewer. `visible_height` in
the camera is how many units fit in the image. Keep it close to the daisy's 6.4, because the
detail of the shadows is fixed in units. Angles are in radians and time is in seconds.

**Colors.** They are linear light, so they look lighter on screen than the same numbers in a
color picker. The exception is the `paper` of `ink_on_paper`, which is the color on screen.
`linear_color`, in `render.py`, turns a screen color, with channels from 0 to below 1, into
linear light.

**Holes.** A surface is drawn as separate points. If you can see through it in the still,
raise the samples of its grid.

## What is in `engine/`

| File | Use it to |
| --- | --- |
| `surfaces.py` | Build blades, ribbons and tubes that follow a curve |
| `geometry.py` | Rotate, mix and wrap points around an axis |
| `cloud.py` | Turn a surface into points with color, gloss and translucency |
| `render.py` | Set the camera and the lights |
| `scene.py` | Describe the scene, which is the `ARTWORK`: its points, camera, lights and medium |
| `medium.py` | Choose light on black, like the tulips, or ink on paper, like the peonies, which set its `paper` and `wash` with `partial` |
| `timing.py` | Decide when things start and end, and ease them |
| `message.py` | Write handwritten text over the scene |
| `scatter.py` | Gather the scene out of loose points |
| `canvas.py` | Look up the sizes of the video, the characters and the render |
| `glyphs.py` | See how each cell gets its character |
| `video.py` | See how the frames are drawn in parallel and encoded |

`Scene` also takes `overlays`, to draw a background or text over the image, and `arrange`, to
move the points after they are lit.

## Rules

- The artwork has to be yours, and suitable for everyone.
- One artwork per pull request, without changes to other people's artworks.
- Do not commit videos.
- Your code is published under the GPL, version 3 or later. Your gallery image and the
  videos of your artwork are published under CC BY-NC 4.0. You keep the copyright of all of
  it.
- If you add a font or any other material, include a license that allows sharing it.
- The code style is in the [Code quality](CLAUDE.md#code-quality) section of `CLAUDE.md`. If
  you are not sure about something, open the pull request and we will sort it out there.
