# Quickstart

You need the .NET 10 SDK, Windows x64 and a GPU with a Vulkan driver.

## 1. Create the project

```bash
dotnet new console -n MyGame
cd MyGame
dotnet add package Arcodiant.Empyrean.Hosting.Glfw
dotnet build
```

`Arcodiant.Empyrean.Hosting.Glfw` is the standard host and brings in the core, graphics and
input packages. The build adds `.empyrean/AGENTS.md` to your project, which points to the
engine docs that ship inside the packages.

## 2. Ask Claude to build the app

Open [Claude Code](https://claude.com/claude-code) in the `MyGame` folder and give it this prompt:

```text
This is a new game on the Empyrean engine. Read .empyrean/AGENTS.md and follow it to the
engine docs in the NuGet package; use those docs, not guesses or engine source. Following
the init recipe, turn this project into a minimal Empyrean game that opens a window and
renders a simple scene, then build and run it to check it works.
```

The docs cover everything else: `docs/AGENTS.md` in the `Arcodiant.Empyrean` package lists
every package and capability, and `docs/new-game.md` covers the decisions worth making in a
game's first week.

## Upgrading

Read the [Changelog](CHANGELOG.md) for every version between yours and the new one.

## Stuck?

Open an issue: a bug report, a feature request or feedback. See the [README](README.md) for
what makes a good one.
