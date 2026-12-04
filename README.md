# Empyrean Issues

Public intake for the `Arcodiant.Empyrean.*` packages. Report a bug, request a
feature or give feedback here; you do not need access to the engine source.
This repository holds no engine code, only issues, labels and these notes.

New to the engine? Start with the [Quickstart](QUICKSTART.md). Upgrading? Read the
[Changelog](CHANGELOG.md).

Pick an issue form: **Feature request**, **Bug report** or **Feedback**. Each
asks for the engine version you assessed against and your honest priority.

## Writing a good issue

- **Make it stand alone.** Someone who has never seen your game should be able to
  build the right thing from the issue. Inline the two sentences of context
  rather than linking to a design document.
- **Ask for the capability, not the implementation.** Describe what you need to
  be able to do. API sketches are illustrative; naming and design are the
  engine's call.
- **Generalise the need and cite your game as the consumer.** A request any game
  could use is schedulable; one shaped like a single game's system is not.
- **Say what you are not asking for.** The out-of-scope list keeps version one small.
- **Be honest about priority and state your interim.** A cheap workaround
  schedules differently from a blocker; both are fine.
- **Split, do not bundle.** One issue per need.
- **Check the docs first.** Read `docs/AGENTS.md` and `docs/api/` inside the
  package at the version you use; the capability may already exist.

## Priority

| Priority | Meaning |
|---|---|
| Blocking | A milestone cannot ship without it and no viable workaround exists. |
| High | On your critical path soon; a workaround exists but is costly. |
| Medium | Wanted; a workaround is in place. |
| Low | Worth having eventually; not scheduled against. |
| Polish | Quality of life; no functional impact. |

## Labels

| Label | Meaning |
|---|---|
| `type:feature`, `type:bug`, `type:feedback` | Set by the issue form. |
| `priority:blocking`, `priority:high`, `priority:medium`, `priority:low`, `priority:polish` | The priority, as assessed by the reporter. |
| `needs-info` | The maintainers asked a question; the reply is yours. |
| `accepted` | Triaged into the engine's plans. |
| `landed` | Shipped. The issue is closed as completed, with a closing comment. |
| `declined` | The engine will not build it; the reason is recorded. |
| `withdrawn` | The reporter no longer needs it. |

When a request ships, the issue gets the `landed` label, is closed as completed,
and receives a closing comment giving the **shipped version** and the
**consumer action**: what your game should now change or delete. Read it before
upgrading. Find shipped requests with `gh issue list --label landed --state closed`.

## Package docs

The docs ship inside each package. After restoring, read `docs/AGENTS.md` in the
`Arcodiant.Empyrean` package (in your NuGet cache), which indexes every package,
and the per-package `docs/CHANGELOG.md` for upgrade notes. [CHANGELOG.md](CHANGELOG.md)
here combines every package's changelog by release; it is regenerated from nuget.org after
each release, so don't edit it by hand.

## License

MIT. See [LICENSE](LICENSE). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
