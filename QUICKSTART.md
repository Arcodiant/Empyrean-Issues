# Quickstart

From an empty folder to a window running an Empyrean game. You need the .NET 10 SDK,
Windows x64 and a GPU with a Vulkan driver.

## 1. Create the project

```bash
dotnet new console -n MyGame
cd MyGame
```

Look up the current version on the
[`Arcodiant.Empyrean` page on nuget.org](https://www.nuget.org/packages/Arcodiant.Empyrean)
and pin it once, in a `Directory.Build.props` beside the project. Every
`Arcodiant.Empyrean.*` package versions off the same release, and a pre-1.0 release can
change public API, so don't float `0.*`. `X.Y.Z` is a placeholder and will not restore:

```xml
<Project>
  <PropertyGroup>
    <EmpyreanVersion>X.Y.Z</EmpyreanVersion>
  </PropertyGroup>
</Project>
```

Replace `MyGame.csproj` with this. `Arcodiant.Empyrean.Hosting.Glfw` is the standard host
and brings the core, graphics and input packages with it. The `win-x64` runtime identifier
is required: the native GLFW, Vulkan-loader and OpenAL libraries only flow with one.

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <RuntimeIdentifier>win-x64</RuntimeIdentifier>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Arcodiant.Empyrean.Hosting.Glfw" Version="$(EmpyreanVersion)" />
    <PackageReference Include="Microsoft.Extensions.Logging.Console" Version="10.0.*" />
  </ItemGroup>
</Project>
```

## 2. Open a window

Replace `Program.cs`:

```csharp
using Empyrean;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;

EmpyreanHostBuilder.CreateDefault(args)
    .UseStandardHost(graphics =>
    {
        graphics.WindowWidth = 1280;
        graphics.WindowHeight = 720;
    })
    .ConfigureLogging(logging => logging.AddConsole())
    .ConfigureServices(services =>
    {
        services.Configure<GameOptions>(o => o.Name = "My Game");
        // Your bootstrapper (content and the first scene) and gameplay systems go here.
    })
    .Build()
    .Run();
```

```bash
dotnet run
```

`Run()` runs the frame loop on this thread and returns when the window closes or the
process gets Ctrl+C. `CreateDefault` already registers the core and `UseStandardHost`
the window, renderer and input, so don't call `AddEmpyreanCore()` or
`AddEmpyreanGraphicsCore()` yourself: the second one fails at startup.

## 3. Read the docs in the package

The engine's documentation ships inside the packages, for the exact version you restored.
After the first build:

- **`.empyrean/AGENTS.md`** appears in your project. It points to the docs in your NuGet
  cache, so point your coding agent at it.
- **`docs/AGENTS.md` in the `Arcodiant.Empyrean` package** is the directory: every
  package, what each capability needs, and how to wire it up.
- **`docs/init.md`** continues from here: content, scenes, a bootstrapper and the first
  entities. **`docs/new-game.md`** covers the decisions worth making in a game's first week.
- **`docs/api/`** in each package is the API reference, one file per public type.

The packages are in your NuGet global-packages folder, under
`%USERPROFILE%\.nuget\packages\arcodiant.empyrean\<version>\docs\`.

## 4. Upgrading

Read [CHANGELOG.md](CHANGELOG.md) for every version between yours and the new one, then
change `EmpyreanVersion`. Also check your shipped requests:
`gh issue list --repo Arcodiant/Empyrean-Issues --label landed --state closed --author "@me"`.

## Stuck?

Open an issue: a bug report, a feature request or feedback. See [README.md](README.md)
for what makes a good one.
