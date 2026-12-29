# Web page and flasher

<https://drlocke.github.io/grind-zero/> – static page, built by `.github/workflows/pages.yml`.

- `build.sh` fetches [ESP Web Tools](https://github.com/esphome/esp-web-tools) (pinned version) and runs `build_site.py`, which copies the
  firmware packages of all releases `v*` into the site and writes `versions.json` and one manifest per version and board.
- `app.js` is the flasher, `show.js` everything that moves (film, display, layers, colours). The flasher works without `show.js`.
- `media/` is generated: `display.json` by `firmware/host/record.sh`, the film by `cad/tools/film.py`, the pictures by `cad/tools/render_models.py`.
  The pictures of the models come from `docs/img/models`.
- *Touch keys* chooses between the packages `<board>` and `<board>_swapped`. Versions before 1.2.1 have no swapped packages.
- The page preselects the newest finished release. While there are only pre-releases, it takes the newest of them.
- The four parts are flashed separately, so the calibration (at 0x9000) stays unless the user ticks *Erase device*.

New firmware version: change `GZ_FW_VERSION` in `firmware/include/Config.h`, add the notes to `CHANGELOG.md`, push the tag `v<version>`.
The release starts as a pre-release ("beta" on the page). After the test on a real scale untick *pre-release* on GitHub; the page updates itself.

Try it locally:

```
pio run -d firmware && python3 firmware/tools/package_release.py /tmp/pkg
sh web/build.sh /tmp/site --local /tmp/pkg && python3 -m http.server -d /tmp/site
```
