# no hello

A minimal English adaptation of [nohello.net](https://nohello.net/en/) by Marcus Chiu, restyled to match the dark Thoughts theme on [marcuschiu.com](http://www.marcuschiu.com). Plain static HTML and CSS: no JavaScript, no build step, no analytics.

Intended live URL: https://git.marcuschiu.com/nohello/ (GitHub Pages).

## Attribution

- Original site and text: [nohello.net](https://nohello.net/) ([source](https://github.com/nohello-net/site)), MIT licensed. See [LICENSE](LICENSE).
- Based on the original [nohello.com](https://web.archive.org/web/20131127020115/http://www.nohello.com/).
- Avatars from *[The Office](https://en.wikipedia.org/wiki/The_Office_(British_TV_series))*, as used by the original site.
- Other languages link to the upstream translations at `https://nohello.net/{lang}/`.

## Run locally

```sh
python3 -m http.server 8849
```

Then open http://127.0.0.1:8849/.

## Test

```sh
python3 -m unittest discover -s tests -v
```

Checks the source prose and chat examples, the eight avatars, relative local references, upstream language links and that no scripts are present.
