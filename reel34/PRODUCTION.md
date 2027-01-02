# reel34 — معركة اليرموك
Everything on screen is built from code: figurines and horses (`world.py`), the movement of the six days (`battle.py`), the map of al-Sham from open elevation tiles (`mapset.py`, `dem.npz`), shots and cameras (`film.py`). No companion, prophet or angel is drawn: a banner, a light and a name stand for them.
1. `sep.py` keeps the voice only, `cut.py` tightens the pauses, `mix.sh <gain>` sets the loudness
2. `words.py` writes the words, `film.py x labels 0 1 26 4` the name plates
3. `render.sh` renders, grades, fills in-between frames and encodes `yarmouk.mp4`
The map and the positions are approximate; the events follow the well-known accounts.
