# art-ascii

A Python program that draws ASCII-art videos. The flowers are 3D shapes built from formulas
with NumPy. They are lit, turned into colored characters and saved as a vertical video,
1080x1920 at 30 frames per second.

| | | |
| :-: | :-: | :-: |
| ![A bouquet of peonies blooms and falls apart into petals](gallery/peonies.webp) | ![A pot of tulips in front of a starry window](gallery/tulips.webp) | ![A daisy sways in the breeze](gallery/daisy.webp) |
| [Peonies](src/art_ascii/artworks/peonies)<br>by @chacalra | [Tulips](src/art_ascii/artworks/tulips)<br>by @chacalra | [Daisy](src/art_ascii/artworks/daisy)<br>by @chacalra |

Zoomed in:

![Detail of a peony made of characters](gallery/close-up.png)

## Try it

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). It downloads Python,
the libraries and FFmpeg the first time you run a command.

```sh
uv run art-ascii daisy still       # output/daisy/still.png
uv run art-ascii daisy 540p        # output/daisy/540p.mp4
uv run art-ascii peonies 1080p     # output/peonies/1080p.mp4
```

| Output | File | Size |
| --- | --- | --- |
| `still` | PNG image | 1080x1920 |
| `540p` | MP4 video | 540x960 |
| `720p` | MP4 video | 720x1280 |
| `1080p` | MP4 video | 1080x1920 |
| `gallery` | Animated WebP, 12 frames per second | 270x480 |

## Limitations

- Only vertical video, 30 frames per second, without sound.
- Every artwork has to loop.
- It does not use the graphics card. The peonies take about four minutes on a desktop computer.

## Add your art

The gallery is open to other people's artworks, and they do not have to be flowers. Each one
is a folder in [`artworks/`](src/art_ascii/artworks) that the program finds by itself, so you
do not edit any other code. The [daisy](src/art_ascii/artworks/daisy/__init__.py) is the
shortest, one file of about 120 lines. Copy it and change it:

```sh
cp -r src/art_ascii/artworks/daisy src/art_ascii/artworks/my_artwork
uv run art-ascii my-artwork still
```

[CONTRIBUTING.md](CONTRIBUTING.md) has the rest of the steps.

## How it works

1. Each surface, such as a petal or a ribbon, is a formula evaluated on a grid, which gives
   thousands of points. An artwork has a function, `clouds(time)`, that returns the points
   at that moment.
2. The points are lit by two lights, one of which casts shadows, and projected through a
   camera onto a small image.
3. That image is divided into 180x160 cells. The brightness of a cell chooses its character,
   except on edges, which get the one that follows their direction: `-`, `/`, `|` or `\`.
4. The frames are sent to FFmpeg, which writes the video.

Steps 2 to 4 are in [`engine/`](src/art_ascii/engine) and are the same for every artwork.

## License

- The code is under the [GNU GPL, version 3 or later](LICENSE).
- The images in [`gallery/`](gallery), and the videos of these artworks, are under
  [CC BY-NC 4.0](gallery/LICENSE): share them with credit to their author, not for sale.
- The fonts, [JetBrains Mono](src/art_ascii/fonts/JetBrainsMono-OFL.txt) and
  [Pacifico](src/art_ascii/fonts/Pacifico-OFL.txt), are under the SIL Open Font License.
