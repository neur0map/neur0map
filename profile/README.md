# How this profile is made

The moving pictures are rendered with Blender. The numbers are drawn every night by a workflow.

- `stats.py` fetches the numbers and draws `numbers.svg`. It needs only Python. `test_stats.py` checks it.
- `source/page.py` writes the `README.md` people see. Change names, links or descriptions there. `--preview <folder>` also writes a local copy that looks like GitHub.
- `source/hero.py`, `keys.py` and `desktops.py` are the 3D scenes, and `hero_labels.py` adds the text on the first one. `encode.sh` turns frames into pictures.

The text on the keys is part of the render, so changing a key's words means rendering `keys.py` again.

To render you need Python 3.13 with `bpy` 5.3.1 (from https://download.blender.org/pypi/), `numpy`, `pillow`, ffmpeg and an NVIDIA card:

```bash
python keys.py 1500 1550 128 156 all
python hero.py all 1600 1200 144 240 rb
python desktops.py 1600 720 96 240 all
./encode.sh ..
```

The scenes read `fonts/` (Archivo wide black as `ArchivoX.ttf`, Geologica as `Geo.ttf`) and `tex/` (desktops from
https://ryoku.dev/showroom as `s_<name>.png`, logos from Simple Icons) in the folder you run them from.

Archivo and Geologica are under the SIL Open Font License. The desktops belong to the people in the showroom.
