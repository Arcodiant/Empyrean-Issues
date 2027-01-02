# Empyrean changelog

What changed for consumers in each release of the `Arcodiant.Empyrean.*` packages, newest first,
grouped by package. A package with no consumer-facing change in a release is not listed
under it. Read the entries for every version between yours and the one you upgrade to.

This file is generated from the `docs/CHANGELOG.md` shipped inside each package on
nuget.org; do not edit it by hand. Links to package docs are reduced to their text: the
docs are in the package, under `docs/`.

## 0.143.2

### Arcodiant.Empyrean.Graphics

- **New: `DenoiseOptions.IrradianceOutput` writes one step of the traced GI filter, for measurement.** `Raw`,
  `RawAccumulated`, `RawRejected`, `Spatial`, `SpatialAccumulated` or `MotionAndDepth` instead of the default `Final`,
  which is unchanged and costs nothing. Nothing to update. See *Measuring one step of the filter* in
  `guides/ray-traced-global-illumination.md`.
- **New: `IRenderTargetReadback` reads `IrradianceDenoiseStage.ActiveIrradianceBuffer`** (linear `Rgba16Float`), which
  faulted before, and **`RenderPipelineBuilder.FindStage<T>()`** returns the stage a preset composed.
- **New: `DenoiseOptions` binds from configuration at `Empyrean:Denoise`.** If your configuration already has a section
  of that name, it now takes effect.

## 0.143.0

### Arcodiant.Empyrean.Graphics

- **Fixed: a surface outside the DDGI probe grid takes ambient and environment light again, not the grid's edge
  probes.** Outside the grid (the probe box grown by one probe spacing), a raster surface under a DDGI preset shades
  from the flat ambient plus environment irradiance, under traced AO, as a ray hit there does, and a hybrid gather ray
  leaving such a surface that meets nothing within `DdgiOptions.Distance` takes the environment in its direction.
  Before, both read the edge probes inside the grid, so an open yard beside a dark probed room went black. Surfaces
  inside the grid are unchanged. **What to update:** nothing; open ground around a probed building is brighter.
- **New: an optional firefly ceiling for traced GI, and NaN-safe traced lighting.** Each gather sample's radiance is
  capped at a luminance ceiling, keeping its hue: `DdgiOptions.MaxRayLuminance` (default
  `DdgiOptions.DefaultMaxRayLuminance`, 8) under every traced GI preset; each DDGI probe ray's at
  `DdgiOptions.MaxProbeRayLuminance` (default `DdgiOptions.DefaultMaxProbeRayLuminance`, 8). On stages you compose, set
  `RayTracedGlobalIlluminationStage.MaxRayLuminance` and `DdgiProbeUpdateStage.MaxRayLuminance`. The ceiling is a biased
  mitigation: light brighter than it, legitimate or not, loses the excess. The defaults are provisional and lose nothing
  in daylit and emitter-lit rooms at half, one and two times their light; known bias, measured in linear HDR: glossy
  spheres under a bright studio environment lose 16% of their raw indirect (6% shaded), and a small, very bright point
  light beside a wall loses 43% raw (5% shaded) for a 99.3% cut in its firefly variance. `float.PositiveInfinity` (or
  `--Empyrean:Ddgi:MaxRayLuminance=Infinity` through configuration) turns it off; a value
  must be at least 2^-14, about 6.1e-5 (the smallest normal half float, the gather's precision), and not NaN. A non-finite sample is always dropped and never reaches a probe or the GI
  buffer, ceiling on or off, and normals at traced hits no longer produce NaN on degenerate geometry.
  `RenderPipelineContext` gains trailing `DdgiMaxRayLuminance` and `DdgiMaxProbeRayLuminance` parameters.
- **Fixed: a traced reflection ray no longer starts below the surface it leaves, or heads under it,** however far the
  shading normal tilts away from the geometric one, so a grazing mirror no longer shows a dark self-hit near the horizon.
- **Fixed: in split-screen, one camera's traced lighting no longer shows in another camera's view.** With two or more
  cameras on one target under a ray-traced preset, the traced sun shadow, AO, GI and reflections were read at the
  position within the camera's rectangle rather than on the screen, so part of each view showed another camera's
  shadows, occlusion or light. `FragContext.viewportUv`, as filled by `makeFragContext(input, fragCoord, viewportRect)`,
  is now the fragment's position on the whole target whenever a traced screen buffer is bound (unchanged for a
  single full-target camera); a custom fragment shader that passes it to `directionalShadowFactor` or
  `ambientOcclusionFactor` needs no change. Do not use it as a camera-rectangle UV under a traced preset.
- **Fixed: a DDGI volume whose probe grid exceeds the device's image-array limit is refused when it is created.** `ILightingService.CreateDdgiProbeVolume` throws an `ArgumentException` naming the probe count, the layers needed and the device limit, instead of a Vulkan validation error at allocation. New `ILightingService.MaxDdgiProbeCount` gives the most probes a volume may have on this device (2,048 on an RTX 5070 Ti). **What to update:** read it before creating a volume and widen the spacing or shrink the region when `DdgiGridTransform.FromBounds(...).TotalProbeCount` exceeds it.
- Static meshes' ray-tracing bottom-level acceleration structures are compacted a few frames after their first
  build, cutting the memory they hold (reported in `GraphicsResidencyStats.MeshBytes`). No API change; traced
  output is unchanged. Skinned, posed and particle structures are not compacted.
- **Fixed: split-screen traced views no longer bleed into each other at the seam.** The traced-visibility (shadow and AO) and GI denoisers read only inside their own camera's rectangle, spatially and from history, and renormalise the filter over the taps kept, so a camera's shadows, AO and indirect light no longer pick up the neighbouring view's pixels along the shared edge. The GI denoiser also writes black instead of a non-finite value. A full-screen camera changes only within three pixels of the framebuffer edge. **What to update:** nothing.
- **Changed: traced ambient occlusion now occludes rough environment and sky-probe specular.** Rough metal indoors no longer reflects open sky: the prefiltered probe's share of the specular (not the traced reflection's) is multiplied by Lagarde's specular occlusion of the traced AO and N.V, an interim until traced glossy reflections. It reaches only `AmbientOcclusionOptions.Radius` (1 m by default), so metal farther than that from any occluder still reflects the probe. A frame with no traced AO composed is unchanged.
- **Changed:** `RayTracingMode.ShadowsAndOcclusion` now also requires `shaderInt64`, and `Reflections` and `GlobalIllumination` also require ray queries. A device without them gets a lower preset (or `Off`) instead of failing at composition. `CanTraceReflections` and `CanTraceGlobalIllumination` include ray queries.
- **Changed:** a NaN or negative `AmbientOcclusionOptions.Radius` or `DdgiOptions.Distance` is refused at startup, and a NaN or negative `RayTracedGlobalIlluminationStage.Distance` throws. 0 still disables, and `+Infinity` is still allowed for the distance.
- **Ray hits take indirect light from one source.** Inside the DDGI grid (the probe box grown by one spacing), a DDGI
  probe, gather or reflection hit takes the grid's irradiance in place of ambient and environment irradiance; outside
  it, ambient and environment as before. Interiors lit by DDGI or the hybrid gather go **darker under a bright sky**,
  since the sky is no longer counted twice. DDGI probe and gather hits now shade diffuse only (no specular); reflection
  hits keep theirs. A gather hit reads the grid with the probes' visibility test, and leaves out a probe that sits inside a wall or behind a one-sided one (its rays meet back faces more than 15 % of the time), so the concave corners of a dark room, and the corners of a corridor bend in one-sided walls, do not glow. A probe ray's own hit leaves out the same probes, so the probes in a dark room next to a lit one round a one-sided corner stay dark. Limits: only the camera's lighting region's grid covers a hit, so a sealed building in another
  region is still sky-lit at ray hits; a metal in a sealed room still reflects the sky in a traced mirror. In the Slang
  module, `shadeRayHitWithoutSlotLights` and `rayHitSlotLights` gain forms taking the grid coverage and a
  diffuse-only flag, `ddgiGridCovers` is new, and `RayHitSurface` gains `diffuseOnly`.

## 0.142.6

### Arcodiant.Empyrean.Dev

- **Write what changed between one frame and the next while you play.** **F4** or the new Diff button on the playback overlay writes the two frames after the press and a colour-delta heatmap to `screenshots/`, and shows the numbers on the panel, which is left out of both frames. The action's id is **`DevPlaybackActions.Diff`**. From code, **`IDevFrameChange`** (registered by `UseDevRun`) does the same: `CaptureAsync(path)` returns a **`DevFrameChange`** with the three paths, `ChangedFraction`, `MeanDifference`, `MaxDifference` and `ChangedBounds`. **What to update:** a game that uses F4 itself now fires both while the panel is shown; rebind either.

### Arcodiant.Empyrean.Graphics

- **`IRenderPipelineSystem.FramesDrawn`** counts the frames the renderer has drawn; an update that draws nothing (a minimised window, a swapchain that went out of date) does not count. A tool that needs two consecutive drawn frames compares it. **What to update:** nothing; an implementation of your own reports -1, not counted, unless it overrides it.

## 0.142.5

### Arcodiant.Empyrean.Navigation

- **Fix: a lone agent no longer creeps through a turn into a narrow aisle.** Local avoidance
  braked for the wall straight ahead even when the path turned before it, so a `NavAgent` with
  nobody near it could spend over a second at a fraction of its `Speed`. Avoidance now runs only
  while another agent on the region is within 12 agent radii; with one that near, a wall ahead can
  still slow a tight turn. **What to update:** nothing; if you widened an aisle to hide the slowdown
  of a lone agent, you can undo that.

## 0.142.4

### Arcodiant.Empyrean.Dev

- **`--capture-at` takes a range of frames: `--capture-at=120-130,300`.** Every frame of the range is captured as before, and the change between them is written too: a colour-delta heatmap per frame after the first (`end.f0121.delta.png`), its numbers in that capture's new `delta` in the `--result` file (`changedFraction`, `meanDifference`, `maxDifference`, `changedBounds`), and one filmstrip of the range (`end.f0120-0130.strip.png`), listed in the result's new `filmstrips`. `AGENTS.md` (*Seeing change between frames*) says how to read them. **What to update:** nothing; single frames work as before and the result file only gains fields.

## 0.141.0

### Arcodiant.Empyrean.Graphics

- **Changed: traced GI, DDGI and reflections are shadowed from the casting lights.** A ray hit in the GI gather (and the hybrid), a DDGI probe ray and a reflection hit are now shadowed from every light that holds a shadow slot: the sun with `CastsShadow`, and each point or spot inside `ShadowOptions`' caster budgets. Indirect light in a shadowed scene is darker, and a sealed or roofed room is no longer lit by a sun outside it. Lights with no slot, and sky bodies outside DDGI, are unshadowed at a hit as before; a directional shadow ray is 32 world units long. Measured on a one-sun scene (RTX 5070 Ti, 1080p, Release, shadow increment): the gather +0.05 ms, a reflection pass +0.04 ms, the DDGI probe update +0.004 ms, and about +0.045 / +0.041 / +0.002 ms per further casting light; treat sub-millisecond figures as approximate. See the ray-traced GI guide, *Shadowed light at ray hits*. **What to update:** remove any `RenderLayerMask` workaround that kept a light out of interiors at ray hits; if lamps in rooms should be shadowed in GI, check `MaxPunctualShadowFaces` and `MaxPointCasters` and that the point and spot shadow-map stages are composed.
- **Changed: the GI gather shadows one rotating sample of its 8 per pixel.** To keep the shadow cheap, the gather traces the slot-holding lights' shadow rays from one of a pixel's samples (a different one each frame) and weights it by eight. Its raw mean is the same, but after the denoiser the indirect light of a shadowed scene reads darker and noisier than with every sample shadowed. What a test observes, denoised, on a 128 x 128 px wall patch of a one-sun room (a known limit, to be improved): the mean is about 45% lower (0.0096 against 0.0176), the absolute standard deviation is 0.0140 against 0.0053, and std/mean is 1.46 against 0.30; against 0.140.0 the mean is 0.0096 against 0.2439, because the sun no longer reaches the room. **What to update:** re-check the brightness of indirect light in sunlit interiors; if it now reads too dark, raise the `Intensity` of the lights or of the `AmbientLight`, or use the DDGI preset or the hybrid (`DdgiOptions.Distance`), which smooth the grain and shadow every ray.
- **Changed: the gather traces 8 samples a pixel by default (was 4).** `RayTracedGlobalIlluminationStage.SamplesPerPixel` is 8, which costs more gather time (about +1.1 ms against 0.140.0 on a one-sun 1080p scene on an RTX 5070 Ti, 0.78 to 1.90 ms; +1.2 ms with the sun casting shadows at the hits) and lowers the grain. **What to update:** nothing, unless you budget the gather's time.
- **Changed: the GI denoiser clamps its history against the filtered neighbourhood.** A gather where hits are rare no longer sits dark on the clamp alone, though it still reads darker than every-sample shadowing (see the one-rotating-sample entry). **What to update:** nothing.
- **Changed: screen-space traced stages start their rays at the surface (`tMin` 0).** The traced sun shadow, AO, GI gather and reflections no longer skip the first 2.5 cm of a ray, which removes the bright line along concave edges. **What to update:** nothing.
- **Changed: a gather hit on the far side of its surface is black and casts nothing, and a packed-position or position-only traced mesh is one-sided by its winding.** Its outside is the side its triangles run clockwise from, as for a rasterised `Mode3D` mesh. **What to update:** a packed or position-only mesh wound the other way goes black in the gather from its intended front, so re-wind it; a two-sided packed surface (a foliage card) is black from behind. DDGI probe rays and reflections are unchanged.
- **Changed: point and spot shadows apply `DepthBias`, `SlopeBias`, `NormalOffset` and `PcfRadius` in a scene with no casting directional light.** They read as zero there before. A punctual-only scene's shadows now match the documented options and are filtered. The punctual shadow pass culls no faces, so a closed caster resting on a receiver no longer leaks a lit line along its foot, and the PCF bias is scaled to the filter kernel, so a lit floor or wall no longer shadows itself. **What to update:** nothing; re-check a punctual-only scene whose bias values you tuned against the old zero.

## 0.140.0

### Arcodiant.Empyrean.Graphics

- **Added: a colour and a light per triangle, at ray hits.** `PrimitiveAppearance` (in `Empyrean`; 8 bytes: `Rgba8 BaseColor` and an
  RGB9E5 `Emission`; `From(Vector3, Vector3)`, `PackRgb9e5`, `UnpackRgb9e5`) is one record a triangle. Pass the
  records with the mesh: `IGraphicsResourceManager.CreateMesh(meshData, ReadOnlySpan<PrimitiveAppearance>)`, the
  overload that also takes per-vertex colours, and the two `QueueMesh` twins; `Mesh.HasPrimitiveAppearance` says a
  mesh has them. A traced-GI, DDGI or reflection hit on such a triangle shades with the record's base colour in
  place of the material's and adds its emission, on unlit, `Lit` and `Pbr` materials alike (a `Pbr` mesh's emissive
  is replaced by the record's), so a coloured panel bleeds its colour and an emissive triangle lights a room.
  Records cost 8 bytes a triangle and are not in the residency ledger. The direct view still draws the material's
  colour, and the instance `Tint` and `Emissive` stay raster only. Creation throws `ArgumentException` for a mesh
  that is not an indexed `TriangleList`, whose index count or a submesh's `StartIndex` is not a multiple of 3, or whose
  record count is not `IndexCount / 3`. See the per-primitive
  appearance guide. **What to update:** nothing, to keep the old look, unless your game substitutes its own `IGraphicsResourceManager`: implement the two new `CreateMesh` overloads, which take the records (the `QueueMesh` twins have default bodies that call them). To use it, build one record per triangle and
  pass them with the mesh; give a base colour of black to an emitter that should add only light.
- **Added: `MeshInstance.UserWord` and `InstancedBatch.UserWord`.** A `uint` the engine never interprets, copied to
  every geometry-info row of the instance (a `LodGroup` uses its instance's word whichever level traces) and read
  in Slang as `HitGeometry.userWord`. A change shows in the next top-level build with no bottom-level rebuild.
  **What to update:** nothing; use it to tell instances of one mesh apart in your own ray-query shader.
- **Changed: the geometry-info row grew from 64 to 96 bytes; visibility ABI 7.** New fields: the records' device
  address (`uint64`) at 64, `UserWord` at 72, a reserved override word at 76 (always 0) and 16 reserved bytes. The
  Slang `HitGeometry` gained `userWord`, `hasAppearance` and `appearance`; `shadeRayHit` and
  `shadeRayHitSkyBodies` gained a form that takes a record, and `import empyrean` now declares `PrimitiveAppearance`,
  `AppliedAppearance`, `unpackRgb9e5`, `applyPrimitiveAppearance` and `loadPrimitiveAppearance`. **What to update:**
  rename a shader's own declaration of any of those five names, which now clashes; re-declare a hand-declared row
  struct in a ray-query stage at 96 bytes (nothing rejects a stale 64-byte declaration, and it reads wrong past
  the first row); recompile every visibility variant against ABI 7 (the engine refuses a stale one at
  registration) and every shader that imports `empyrean`.
- **Changed: `Lit` materials take DDGI and traced GI.** A `Lit` surface under a DDGI or traced-GI pipeline reads
  the traced indirect diffuse in place of the flat ambient, as a `Pbr` surface does, so its look changes
  (coloured bounce reaches it, and a lit room under GI is brighter). A pipeline with neither is unchanged.
  **What to update:** check the look of `Lit` scenes under these pipelines; reference images move.

## 0.139.3

### Arcodiant.Empyrean.Graphics

- **Added: wireframe view.** `Camera.Wireframe = true` draws the camera's scene meshes as their triangle edges,
  with any material, switched at run time per camera; sprites, tile layers and scene text draw as the outlines of
  their quads. Only the colour pass changes; shadows, the depth prepass and
  traced effects still draw filled. `IVulkanDeviceManager.SupportsWireframe` says whether the device can (it needs
  dynamic polygon mode and `fillModeNonSolid`, which the engine now enables when reported); where it cannot, the
  camera draws filled. **What to update:** nothing. The package now depends on `Arcodiant.Vulkan` 0.8.0.

## 0.139.2

### Arcodiant.Empyrean.Geometry

- **Added: `PositionUvNormalAttributesVertex`** (`PositionUvNormalVertex` plus four game-defined `Vector4`s,
  `Attribute0` to `Attribute3`, 96 bytes) and the per-vertex semantics `VertexSemantic.Attribute0` to `Attribute3`
  (shader input locations 26 to 29). The graphics package draws such a mesh on its standard path and hands the
  values to a fragment variant. **What to update:** nothing.

### Arcodiant.Empyrean.Graphics

- **Added: game-defined per-vertex values for fragment variants.** Build a mesh from the new
  `PositionUvNormalAttributesVertex` (`PositionUvNormalVertex` plus four `Vector4`s, `Attribute0` to `Attribute3`, 96
  bytes), static or streaming, and a fragment variant reads the four values interpolated across each triangle by
  declaring the entry-point input `[[vk::location(16)]] float4 vertexAttributes[4] : TEXCOORD16`. `Mesh.Update` on a
  streaming mesh rewrites them each frame. Every pass draws such a mesh with the standard shaders (shadows, depth
  prepass and cutaway included), and without a variant it renders as a `PositionUvNormalVertex` mesh does.
  `StandardShader.AttributesVertexLayout` is the layout a custom vertex type must match. A variant that declares
  location 16 on a mesh without the values draws with the standard fragment stage and logs a warning naming the
  variant and the layout. See the meshes and vertex layouts guide. **What to update:** nothing. To use it, switch
  the mesh's vertex type and add the location-16 input to the variant. Values packed into the UV as a workaround
  can move to an attribute, which frees the UV for texturing again.

## 0.139.1

### Arcodiant.Empyrean.Physics

- **Added: `Joint.SpringTarget` (`JointSpringTarget`)** picks the pose a `SwingTwist` or `Hinge` spring pulls
  toward. `RestPose`, the default, keeps today's behaviour (the axes lined up). `Authored` pulls toward B's
  orientation relative to A's when the joint was first built, kept through live edits. A live change takes
  effect at the next collision update, as the other spring fields do. `JointDefinition` gains `SpringTarget`
  and `AuthoredRotation` (filled in by the collider mirror). **Consumer action:** a joint whose bodies are
  authored rotated away from the axis-aligned pose and should spring back to how they were placed sets
  `SpringTarget = JointSpringTarget.Authored`; nothing to change otherwise.

## 0.139.0

### Arcodiant.Empyrean

- **`IContentHotReload.ExpectWrite(path, content)`**: a tool that writes a content file and reloads it itself says
  so first; the watcher's change for that path is then dropped (no reload, no `Changed`) while the file holds those
  bytes. A change to other bytes is reported as before. If you implement `IContentHotReload`, add the method.

- **Content write-back (opt-in, for tools).** `AddEmpyreanContentProvenance()` also registers `IContentWriteBack`:
  `TryApplyLive` sets an authored-form `ContentEdit` on a live entity, `TrySave` writes edits to the scene file
  (keeping comments, field order, layout, encoding and line endings; only the edited value's bytes change, or the
  one entity definition an add or remove touches) and reloads the path in `IContentRegistry`; replace-load the
  scene yourself. `ComposeOverride` builds a whole-component override from the inherited value. The pure writer
  is `ContentWriteBack.Apply` / `TryApply`. See `content-write-back.md`.
- **Content write-back to archetype files.** An edit can address an archetype file: its root (`extends` and the
  `components` block) or a definition under `children`. `IContentWriteBack.GetAffected` lists the instances an edit
  to a layer reaches, and `TryApplyLive` now applies an edit to all of them (an edit to an archetype layer changes
  every instance that does not override the property nearer, not only the one passed). `ComposePromote` moves an
  instance's override into one of its archetype files. A custom property edits live by re-running its handler.
  `TryWriteValue` serialises a runtime value with the loader's options and names the member a content handle
  cannot write. `IEntityProvenance.GetArchetypeIds` lists every archetype the registry knows.
- **Added: `CustomPropertyDescriptor`** and `IArchetypeBuilder.Custom(name, handler, descriptor)`, so an editor can
  offer a custom property; `ResolvedArchetype.CustomPropertyDescriptors` holds them. If you implement
  `IArchetypeBuilder` or `IEntityProvenance` / `IContentWriteBack` yourself, add the new members.
- **Added: `IComponentMetadata`.** Describes component types for tools: `Describe`, `TryDescribe` (the name a file uses, aliases included) and `All`, which leaves out a type the serialiser cannot describe (one with a `ref struct` member such as a `ReadOnlySpan<T>` property). Each
  `ComponentInfo` lists `ComponentMember`s (the members the scene loader reads, with `Kind`, `Range`, `Unit`, `Description`, boxed `Get` / `Set`).
  New attributes `[NotAuthored]`, `[Unit]`, `[Color]` and `[Step]`, and the marker interface `IContentReferenceConverter` for a
  converter that reads a content path. `[Range]` and `[Description]` from `System.ComponentModel` are read too. See `tools.md`.
- **Added: `IComponentAccess`.** Untyped access for tools: `GetComponentTypes`, `Has`, `TryGet` (a boxed copy),
  `Set` (adds or replaces, `[RequiresComponent]` honoured) and `Remove`, by `Type`, with no registration for
  game-defined components. Registered by the core registration. See `tools.md`.
- **Added: `ISceneManager.TryGetEntityKey(Entity, out string?)`**, the reverse of `TryGetEntity`. Default body
  returns false, so outside implementers still compile.
- **Added: `ToolEntity`.** A marker component for an entity a tool made for its own drawing or control; editors hide it
  and saves skip it.
- **New package `Arcodiant.Empyrean.Editor`:** an in-process content editor drawn with the engine's own UI over the running game. Reference it from a dev host and call `AddEmpyreanEditor()` beside `AddEmpyreanUi()` and `UseDevRun(args)`; F9 opens a shell with Edit / Play / Stop over the dev run's edit mode. It can also ride in the dev-tools code mod. Optional and dev-only; its API may change before 1.0.
- **Content provenance (opt-in).** `AddEmpyreanContentProvenance()` makes the loader record, for each entity
  built from a scene file, an archetype's `children` or `Spawn`, the files and definitions it came from;
  read it through `IEntityProvenance` (`TryGet`, `TryResolve`, `GetEntitiesUsing`, `TryGetArchetypeLayer`).
  For editors and inspectors: without the registration nothing is recorded.
- **`IContentRegistry.TryGetWritablePath`** reports the full path of a content file when a directory mount
  serves it, or why it is not writable. A custom `IContentRegistry` needs no change (the default says no).

### Arcodiant.Empyrean.Dev

- **The dev-tools mod can carry the editor.** The mod class (`DevToolsCodeMod`'s derived one) can reference `Arcodiant.Empyrean.Editor` and call `AddEmpyreanEditor()` after the base `ConfigureServices` on a dev run, so F9 opens the editor in a game that only calls `UseCodeMods()`; `dev-tools-mod.md` (*Carrying the editor*) has the lines. `DevToolsCodeMod` itself and this package do not reference the editor, and no API changed. `dev-host.md` has a new step 8 for the dev host.
- **Edit mode.** `UseDevRun` registers **`IDevEditMode`** (`Edit`, `TryPlay(out reason)`, `TryStop(out reason)`, `Exit`, `IsEditing`, `IsPlaying`), and `--edit` enters it before the first frame. Editing holds `ITimeService.Paused` against the game clearing it, so the scene under run stays still while frames render and tools change it. `TryPlay` captures the edit state and runs the game; `TryStop` restores it and is back in edit mode. The capture and restore go through **`IDevEditSnapshot`**, whose default restarts the scene from its file (unsaved edits are lost, entities are new); replace it after `UseDevRun` to keep unsaved edits.
- **`IDevPlayback.Step` does nothing while editing**, so a step can no longer change the state being edited; the playback overlay hides its Step control then. Play from edit mode to run the simulation.
- **The overlay's F5 in edit mode plays and stops.** While editing, F5 or the overlay's Play button calls `IDevEditMode.TryPlay` (a refusal shows on the panel); while playing from edit mode it calls `TryStop`, returning to the edit state. Outside edit mode it toggles the pause as before.

### Arcodiant.Empyrean.Editor

First release of the package: an in-process content editor drawn with the engine's own UI. Optional and dev-only; its API may change before 1.0. It references `Arcodiant.Empyrean.Dev`, `.Ui`, `.Graphics` and `.Input`.
- **Attaching** (guides/attaching.md). Three routes: a package reference in a dev build, the per-game dev host, or the dev-tools code mod (the mod class adds `AddEmpyreanEditor()` after the base on a `--dev` launch, with no change to the game's `Program.cs`). The editor is decided when the host is built, so a game without the UI or an input backend gets none, with the reason logged once. `AGENTS.md` lists the four guides in reading order.
- **`AddEmpyreanEditor()`**, beside `AddEmpyreanUi()`, adds **`IEditor`** (`IsOpen`, `ViewportRect`, `Open`, `Close`, `Toggle`) and **`IEditorSelection`** (`Selected`, `Select`, `Changed`). F9 opens and closes the shell (`EditorActions.Toggle`, rebindable): a toolbar with Edit, Play and Stop over `IDevEditMode` and a status line, a "Scene" region on the left and an "Inspector" region on the right with splitters, and the game's frame showing through the middle, where the pointer reaches the game.
- **Input capture.** While the scene is being edited the editor's input mode (`EditorActions.EditingMode`) is the only transient mode, so the game's own actions do not fire; `ModeId.Global` actions and raw `IInputService` polling still see input.
- On a host without the UI or input services the editor is left out and the reason is logged once.
- **Viewport** (guides/viewport.md). While editing, the view comes from an editor camera
  (a `ToolEntity` in the game camera's scene, starting at its pose); Play, leaving edit mode and closing the
  editor hand the view back. Mode3D: orbit (Alt + left drag), pan (middle drag), zoom (wheel), fly (hold the
  right button, WASD, Q and E, Shift faster), frame the selection (F). Mode2D: pan and zoom. A left click selects
  the nearest hit of every `IEntityPickSource` (colliders when physics is present, render bounds always; tool
  entities never) and a click on nothing clears. The selection is outlined on top with debug draw.
- A scene replace-load (a save restarts the scene) destroys the editor camera with it; the viewport now notices and takes the view over again instead of throwing from picking.
- The editor camera now draws into the viewport pane only (its `Camera.ViewportRect` follows the pane through splitter drags and window resizes), so the game view is no longer offset or cropped behind the panels.
- The selection outline and gizmo handles are drawn: the editor now updates after `IDebugDraw` clears its lists each frame, where before its lines were cleared before the frame was drawn.
- The inspector no longer lists components the engine attaches itself: non-public or `[NotAuthored]` types (`SceneTag`), and a component attached only because another requires it (`WorldTransform` under `Transform3D`) when no file names it. A **show engine components** toggle under the inspector's header lists them as read-only runtime rows.
- The inspector's number, vector and orientation rows follow a change made outside them (a gizmo drag) as it happens. An entity with no key and no archetype is labelled by its definition's index in its file (`Entity #2`), which a reload after a save keeps.
- **Transform handles** (guides/viewport.md). The selection gets translate
  (three axes, three planes), rotate (three rings) and scale (three axes and uniform) handles, drawn on top at one
  size on screen; W / E / R choose the mode while the pointer is in the viewport, and a handle under the pointer wins
  over click-to-select. Translate moves in world axes (a parented entity's value is converted to its parent's space);
  rotate and scale work in the entity's own axes. Holding Ctrl snaps by **`EditorOptions`** (`TranslateSnap` 0.5,
  `RotateSnapDegrees` 15, `ScaleSnap` 0.1; `services.Configure<EditorOptions>(...)`). The handles edit the transform
  the entity authors: `Transform3D` (or `Transform2D` in a 2D scene), else an authored `WorldTransform`, else none,
  with the reason in the status line; a handle never adds a component. A drag is live, one undo step on release,
  and Escape puts it back and records nothing. A rotation is saved as `X, Y, Z, W`, or as `Pitch`, `Yaw` and `Roll` in degrees where the file wrote euler shorthand.
- **Saving and undo** (guides/saving-and-undo.md). Save (toolbar, Ctrl+S) writes each
  unsaved edit to its source file, asks before overwriting a file changed on disk, then reloads the archetypes and
  replace-loads the scenes that used what was written. Undo and redo (Ctrl+Z, Ctrl+Y / Ctrl+Shift+Z) over one
  history; unsaved edits are applied again after a reload and kept through play from edit. Renaming a key asks
  first. New **`IEditorSession`** for scripts and agents, and `EditorActions.Save`, `Undo`, `Redo`.
- **Inspecting and editing** (guides/inspecting-and-editing.md). The left
  region is an entity tree (one root per scene, entities under their parents, `ToolEntity` entities left out,
  unsaved files marked `* `) with an Archetypes tab; the right region is an inspector with one section per
  component, each shown as overridden, inherited or runtime, a widget per member kind, revert, promote, add and
  remove component, custom properties, and a choice of edit target (the instance or one of its archetypes). An
  archetype can be inspected and edited itself. While the game runs, edits are live only.
- `AddEmpyreanEditor()` now also calls `AddEmpyreanContentProvenance()`.

### Arcodiant.Empyrean.Geometry

- **`IEntityPickSource`** (new): `TryPick(sceneId, ray, maxDistance, out entity, out distance)` finds the
  nearest entity a world-space ray hits in one scene. Register any number with
  `TryAddEnumerable(ServiceDescriptor.Singleton<IEntityPickSource, T>())` and resolve them as
  `IEnumerable<IEntityPickSource>`; ask each and keep the nearest hit. `AddEmpyreanPhysics()` registers one over
  colliders and `AddEmpyreanEditor()` one over render bounds; a game can use them for its own click-to-select.

### Arcodiant.Empyrean.Graphics

- **Added: gradient rects.** `IScreenPrimitives.DrawRectGradient(rect, topLeft, topRight, bottomLeft, bottomRight)` fills
  a rect with one colour per corner, blended bilinearly; `DrawRectGradientHorizontal` and `DrawRectGradientVertical` are
  the two-colour forms. Colours are linear and blend in linear light by default; pass `GradientInterpolation.Srgb` to
  blend the sRGB values as a CSS gradient does. Channels clamp to 0..1. It clips, orders and batches as `DrawRect` and
  allocates nothing per call. A custom `IScreenPrimitives` compiles unchanged (the defaults draw nothing). See the
  immediate drawing guide, *Gradient rects*.
- **Changed: debug-draw entities carry `ToolEntity`.** Each entity `IDebugDraw` creates is marked so editors hide it
  and saves skip it.
- **Added: debug draw.** `IDebugDraw` (registered by every graphics core) hands out a `DebugDrawList` per scene and
  `RenderMode` with `Line`, `Box` (axis-aligned, or a local box under a world matrix for a selection outline) and
  `Sphere`, drawn for the current frame only, depth-tested or `onTop`. Hold the list from `Get`; draw from a system's
  `Update`. Steady-state calls allocate nothing. See `recipes/debug-draw.md`.
- **Added: `MeshInstance.DrawOnTop`.** An instance with it set draws after everything else its camera draws, with
  no depth test or write, so it shows through whatever is in front of it.

### Arcodiant.Empyrean.Physics

- **`AddEmpyreanPhysics()` registers an `IEntityPickSource`** (from `Empyrean.Geometry`) over each scene's
  collision world: the nearest collider on a world-space ray, as drawn, with the entity and the world distance.
  A collider with nothing drawn (a trigger volume) is pickable through it. Nothing to change; resolve
  `IEnumerable<IEntityPickSource>` to use it.

### Arcodiant.Empyrean.Ui

- **Fixed:** a `PropertyGrid` section's title button now fills its header row's height; it was content-sized (32 pixels with the default padding) and covered the first row's label below a 24-pixel header.
- **Added: virtualised property grid rows.** `PropertyGrid.Virtualise` (set at creation, default false) lays the grid out
  as fixed-height rows of `PropertyGrid.RowHeight` (default 24) and gives widgets only to the rows in view, so a grid of
  hundreds of rows costs a frame about what a small one does. Rows, sections and value widgets stay the caller's objects
  while out of view; a row holding focus, a drag or an open dropdown or colour picker stays realised until it lets go.
  A value widget taller than the row is not clipped, and a container the caller fills loses its children when its row
  scrolls out: use composite value widgets. See the property grid guide.
- **Added: gradient backgrounds.** `UiGradient` (one linear colour per corner, or `Horizontal` / `Vertical`, and an
  `Interpolation`: linear light by default or `GradientInterpolation.Srgb`) is taken by `Panel.BackgroundGradient`
  (drawn instead of the flat `Background`), `Button.BackgroundGradient` (tinted by the state colour), `PanelSpec` and the
  `BackgroundGradient` theme field on `Panel` and `Button`: `["#fff", "#f00", "#000000", "#000000"]` or
  `{ "from", "to", "direction" }`, with `"srgb"` or `"interpolation": "srgb"` to blend in sRGB. A panel with no
  gradient draws as before. `IUiService` gains `DrawRectGradient`, `DrawRectGradientHorizontal` and
  `DrawRectGradientVertical`; an implementation of `IUiService` outside the engine has to add them.
- **Added: `ColorPicker`.** A swatch that opens a popup editor under itself (above when short of room): a smooth saturation / value square, a hue bar and an alpha bar (`Alpha`) that show at each point the colour picked there, red / green / blue / alpha number fields in 0-255 and a hex field. `Value` is linear RGBA like every other colour here; the editor's numbers and hex are sRGB. `OnValueChanged(colour)` fires on every change and `OnCommitted(before, after)` once at the end of a drag or an entry; Escape closes and restores the colour it opened with, a click outside keeps it. Setting `Value` from code fires neither. `Open()`, `Close()`, `IsOpen`, `Enabled`, `FrameColor`, `PopupColor`; scene content gains `ColorPickerSpec`, and themes the `ColorPicker` style (`Color`, `Background`). See the colour picker guide.
- **Added: `PropertyGrid`, labelled rows in collapsible sections.** A scrolling list of `PropertyGridSection`s (a header with an expand mark, title and trailing widgets, and `PropertyGridRow`s) where each row is a label, any value widget, an optional trailing widget, an indent level and a tooltip, all sharing one label column (`LabelWidth`) the person drags, between `MinLabelWidth` and `MinValueWidth`. `PropertyRowEmphasis` (`Normal`, `Dimmed`, `Emphasised`, `Disabled`) styles a row through the theme variants `dimmed`, `emphasised` and `disabled` on `Panel` and `Label`, and `Disabled` switches off the value widget. Rows and sections are added, inserted, removed and replaced on a shown grid without rebuilding the others, keeping the scroll position and which sections are collapsed. See the property grid guide.
- **Added: `Checkbox` and `Dropdown`.** `Checkbox` is a tick box with an optional `Text` label: `Checked`, `OnChanged`, `ChangedAction` (a `bool` payload), `Enabled`, `FocusPolicy`, and `RestColor`, `HoverColor`, `FocusColor`, `CheckedColor`, `DisabledColor`, `MarkColor`. `Dropdown` shows one of `Items` and opens a scrolling `Menu` list under itself (above when short of room): `SelectedIndex`, `OnSelectionChanged`, `SelectionChangedAction` (an `int` payload), `MaxVisibleItems`, `Enabled`, `Open()`, `Close()`, `IsOpen`, and the same colours. A click anywhere on a checkbox's row, its label included, toggles it; an open list is as wide as its widest item, never narrower than the dropdown. Both toggle or open on a click, Space or Enter, and the gamepad confirm button; setting `Checked`, `SelectedIndex` or `Items` from code fires no callback. Scene content gains `CheckboxSpec` and `DropdownSpec`, and themes the `Checkbox` and `Dropdown` styles. See the new checkbox-and-dropdown guide.
- **`Panel.DrawsBackground`** (default `true`): set it `false` for a hole in the UI the game shows through, such as an editor viewport. The panel then draws no fill and does not occupy the pointer (`IsPointerOverUi`, click consumption, `WidgetAt`) unless a child there takes it or `ReceivesPointer` is set; it still lays out and clips its children.
- **Added: `NumberField` and `VectorField`.** `NumberField` is a number the person drags sideways (`Step` per four pixels, Shift ten times, Alt a tenth) or types into (click or Enter; Enter or losing focus commits, Escape cancels, non-numbers revert), with `Value`, `Min`, `Max`, `Step`, `Decimals`, `WholeNumbers`, `Label`, `Suffix` and `Disabled`. `OnValueChanged(value)` fires on every change and `OnCommitted(before, after)` once per finished edit; `ValueChangedAction` and `CommittedAction` name the matching UI actions. `VectorField` is two to four of them labelled X, Y, Z and W over one `Vector4`, with `OnValueChanged(value, component)` and `OnCommitted(before, after, component)`. Both have themes (`NumberField`, `VectorField`) and scene specs (`NumberFieldSpec`, `VectorFieldSpec`).

## 0.138.2

### Arcodiant.Empyrean.Graphics

- **A scene `Material` that names a multi-material model now logs a warning.** Such a
  `MeshInstance` draws every primitive with one material (the first primitive's that has one),
  as before. To draw each part with its own materials from a scene file, replace the
  `MeshInstance` with `"ModelParts": { "Model": "..." }` and `"initialisers": [ "ModelParts" ]`.
  `Model.Material` and `ModelPart.Material` are now documented as that first-primitive material,
  not the file's first declared one; the behaviour is unchanged.

## 0.138.1

### Arcodiant.Empyrean

- **Reserve capacity before creating many entities at once.** New `ComponentArray<T>.EnsureCapacity(capacity)`,
  `IEntityManager.EnsureCapacity(capacity)`, `ISceneManager.EnsureCapacity(sceneId, capacity)` and
  `IHierarchyManager.EnsureCapacity(parent, childCount)` size the component, live-entity, scene and parent-child
  collections once, so a first burst of thousands of entities no longer doubles each of them on the way up (the
  copies, and the full garbage collection they can set off mid-frame). Each takes the total to hold, like
  `List<T>.EnsureCapacity`. The interface members are no-ops by default, so an implementation of your own still
  compiles. Nothing to change unless you create entities in bulk; see *Creating thousands of entities in one frame*
  in `engine-model.md`.

## 0.138.0

### Arcodiant.Empyrean.Graphics

- **Added: a font, a background and a hit id on a text run.** `TextColorRun` gains three init-only properties: `Font` (`IFont?`, null is the text's font), `Background` (`Vector4`, alpha 0 is none) and `HitId` (`int`, 0 is none); `TextStyle` gains `BackgroundPadding` (`Vector2`). The positional constructor is unchanged. The overlay `DrawText` with a style now draws a run's font: faces share one baseline per line, a line is as tall as its tallest face, and kerning is zero across a font change. `DrawText` ignores `Background`, `HitId` and `BackgroundPadding` (a UI label draws them), and a `TextSprite` ignores a run's font, logging one warning. **What to update:** nothing; text with colour-only runs draws as before. A HUD that drew one string per font and lined them up by hand can draw one string with font runs.

### Arcodiant.Empyrean.Ui

- **Fixed: a vertical `SplitPane` splits by its ratio, and a `TextView` clips to whole pixels.** `FlexBasis.Zero` now takes effect along a vertical stack's height as well as a horizontal stack's width, so a flex child of a vertical stack with a zero basis is placed at its weight's share even when its content is taller; before, a vertical `SplitPane`'s panes were each at least their content's height and ran past the split (at UI scale 2, a pane's content drew down over the widgets below). A `TextView`'s text and gutter clip is its rect rounded to the pixels its own background fills, so at a fractional position its top row no longer draws one pixel row over the widget above. **What to update:** a vertical stack whose `Flex` children set `FlexBasis = FlexBasis.Zero` (which did nothing there before) now sizes them by weight, from a zero basis; to keep the old height (content plus its share), set `FlexBasis = FlexBasis.Content`, the default, or remove the setting.
- **Added: selection and copy in the long-text view.** `TextView.Selectable` (default true), `SelectionColor`, `HasSelection`, `SelectionStart`, `SelectionEnd`, `SelectedText`, `Select`, `SelectAll` and `ClearSelection`; `TextPosition` is `(Line, Index)`, the index a UTF-16 index into the line, as it is in every position the view takes or returns. It shares the selectable label's gestures and keys. The player drags, double-clicks a word, triple-clicks a line or Shift+clicks to select, and a focused view takes only the arrows, Home, End and the page keys (alone, with Shift or with Ctrl), Ctrl+A and Ctrl+C; without Shift the keys scroll. Every other key reaches the game's key bindings and the UI's shortcuts, Escape clears the selection and drops focus, hover takes focus from it only while nothing is selected, the selection stays when focus leaves (a context-menu item can read `SelectedText`), and a double-click that selects a word raises one `OnClick`, as on a `Label`. A view's own keys still fire the game's bindings while it is focused, and a binding on a bare letter also fires under Ctrl+C or Ctrl+A unless the game binds that chord; a held key repeats at the UI's navigation repeat, not the operating system's. **What to update:** a view that must not select sets `Selectable` to false, so it takes no selection keys and keeps its scrolling keys; a focused view, selectable or not, no longer passes the arrow keys on to focus navigation.
- **Added: selectable labels.** `Label.Selectable` lets the player select a label's text with the pointer (drag, double-click a word, triple-click a paragraph, Shift+click) and the keyboard (Shift with the arrows, Home and End; Ctrl+A) and copy it with Ctrl+C, without editing it; `SelectionColor`, `HasSelection`, `SelectedText`, `SelectAll()` and `ClearSelection()` go with it. A selectable label takes focus on a press but is not a Tab stop. A focused label takes only the arrows, Home and End (alone, with Shift or with Ctrl), Ctrl+A and Ctrl+C; every other key reaches the game's key bindings and the UI's shortcuts, and Escape clears the selection and drops focus; hover takes focus from it only while nothing is selected. Its own keys still fire the game's bindings, and a binding on a bare letter also fires under Ctrl+C or Ctrl+A unless the game binds that chord. A held key repeats at the UI's navigation repeat, not the operating system's. The selection stays when focus leaves (so a context-menu item can read `SelectedText`) and clears on a new press, `ClearSelection()`, Escape or a different `Text`; an equal `Text` keeps it. A label takes pointer events only while `Selectable` is on, a run handler is set or `RunCursor` is set, and a `ReceivesPointer` the game set is kept. **What to update:** replace a read-only `TextField` or a `Copy` button used only to let the player copy text with a selectable label; make a block of paragraphs that must select together one label.
- **Added: run hit ids on a `Label`.** A `TextColorRun` in `Label.TextStyle` may set `HitId`; `Label.HitIdAt(point)` returns the id of the run under a point (0 for none), `OnRunHover` and `OnRunClick` take the id (hover gives 0 on leaving; click needs press and release on the same id), and `RunCursor` shows a cursor shape over a run with an id. While any of them is set the label takes pointer events; clearing them gives the pointer back, and `ReceivesPointer` keeps the game's own value. **What to update:** replace a transparent button laid over a link in a label with a run id and these members; change the run's colour in `OnRunHover` for a hover look.
- **Added: `TextView` and `TextDocument`, a long-text view.** A leaf widget over an engine-owned `TextDocument` (`Append`, `Insert`, `Set`, `SetRuns`, `RemoveRange`, `Clear`, `SetNumbers`, `TabSize`) that draws only the lines in view, so a million-line file costs what its visible rows cost. Lines sit on a monospace cell grid (the advance of `0`; tabs to stops; `ColumnOf`, `IndexOf`, `TextPosition`, `PointOf`, `PositionAt`), take colour runs with backgrounds, and show one or two line-number gutters (`GutterCount`; `SetNumbers` with 0 for a gap). By default lines do not wrap (`Wrap` turns soft wrap on): a long line scrolls horizontally (`ScrollX`, the horizontal wheel or Shift with the wheel) with the gutters held. `ScrollLine`, `FirstVisibleLine`, `LastVisibleLine` (line indices, not rows, under wrap) and `WheelStep` scroll and report it. Nothing signals a copy; poll `IClipboard`. `Offset` and `Size` are in layout units, so a window-filling layout is recomputed when the UI scale changes. **What to update:** nothing; replace a hand-virtualised list of one label per line with a `TextView`.
- **Added: `TextView.Wrap`, soft wrap for the long-text view.** Off by default. With it on, a line longer than the text area takes as many rows as it needs: a row breaks after the last space or tab that fits (inside a token longer than the row), continuation rows hang at the line's leading whitespace capped at half the width, a tab keeps its stop from the line's start, and gutter numbers draw on a line's first row only. While it is on, `ScrollX` reads 0, a set is ignored and the horizontal wheel does nothing. Only the lines in view are wrapped and cached.
- **Added: scrollbars, keys, `ScrollToLine` and `FollowEnd` on `TextView`.** A bar shows on each axis that does not fit (`ShowScrollbars`, `ScrollbarWidth`, `TrackColor`, `ThumbColor`, `ThumbHoverColor`, `ThumbDragColor`) and takes its room from the text area; a focused view scrolls with Up, Down, PageUp, PageDown, Home, End, Left and Right; `ScrollToLine(line, align)` and `ScrollTo(position)` are held until the view and document can honour them; `IsInView(line)` and `FollowEnd` complete the set. A bar takes its room from the text area, so the text is narrower by the bar's thickness when it shows. With `Wrap` on, the vertical bar's width is kept out of the wrap width whether or not the bar shows (set `ShowScrollbars = false` to use the full width), so a document growing past the view does not rewrap, and the thumb, keys, `ScrollToLine`, `ScrollTo(position)` and `FollowEnd` work over wrapped rows.
- **Added: `TextView.MeasuredLineCount` and `TextView.EstimatedRowCount`.** With `Wrap` on, the lines out of view are counted a bounded number a frame, so a large document's row count is an estimate that settles over the first seconds (and after a width or text change) while the rows in view stay exact; these two read how far it has got. Both are the line count with `Wrap` off. **What to update:** nothing.
- **Added: line and range backgrounds, and hit-testing, on `TextView`.** `TextDocument.SetBackground(line, color)` and `BackgroundOf(line)` colour a whole line (alpha 0 is none; a diff's added and removed lines); `TextView.Ranges` (`ReadOnlyMemory<TextRangeMark>`, your own buffer, read each frame) colours a span from one `TextPosition` (a line and a UTF-16 index) to another, one rectangle per row it crosses; `MarksCoverGutters` (default true) lets a line background cover the gutters. `TextView.HitAt(point)` returns a `TextViewHit` (`Position`, `Area` of `Text`, `FirstGutter` or `SecondGutter`, and the `HitId` of the run under the point) or null on a bar or past the last row, and `PositionAt` is the same lookup clamped to the nearest row. `OnHover` (when the line, index, area or id under the pointer changes, and null on leaving) and `OnClick` (press and release on the same line and area) run on the deferred dispatcher; `RunCursor` shows a cursor shape over a run with a hit id.
- **Added: a font and a background per run on a `Label`.** A `TextColorRun` in `Label.TextStyle` may set `Font` and `Background`; the label lays its text out as one wrapped paragraph across the faces (lines as tall as their tallest face; `Wrap`, `MaxLines`, `Overflow = Ellipsis` and `Align` apply, the ellipsis taking the face and colour of the last visible character) and paints each run's background under its glyphs, grown by `TextStyle.BackgroundPadding` (multiplied by the UI scale factor; paint only, it never changes layout). **What to update:** assign `Label.TextStyle` again after changing a run's font, start or length in place; a label whose runs set neither a font nor a background is unchanged.

## 0.137.6

### Arcodiant.Empyrean.Graphics

- **Changed: an equal graphics pipeline description returns the same `Pipeline`.** `IPipelineManager.CreateGraphicsPipeline` with a description equal to one already built (the same SPIR-V bytes and the same value in every other field) hands back that `Pipeline` instead of building another, and `PipelineBuildCount` does not move. Each call takes one ownership and `Destroy` releases one; after the last, the pipeline is kept for the next equal description, the oldest kept ones are freed past a fixed number, and the rest when the manager is disposed. A render pipeline rebuilt with the same stages (`IRenderPipelineSystem.Rebuild()`, a preset switch and back) no longer rebuilds its graphics pipelines, which under the Vulkan validation layer can cost tens of milliseconds each for a large shader. Compute and ray-tracing pipelines are unchanged. **What to update:** call `Destroy` once per `CreateGraphicsPipeline` (destroying a graphics pipeline again once no owner holds it, while it is still kept, now throws `InvalidOperationException`, where it used to be a double free; once it has been freed past the limit or by disposing the manager, a repeat destroy is still a double free) and never use a `Pipeline` after destroying it, since another owner may hold the same one; code that counted on two equal descriptions giving two distinct `Pipeline` objects should compare descriptions instead.

## 0.137.4

### Arcodiant.Empyrean.Ui

- **Changed: `ContainerWidget.Add` moves a widget that is already in a UI tree, with its whole subtree.** Adding a live widget makes it the last child (a child of the same container moves to the end); its descendants come with it in order, their handles stay live with their state (a `TabBar` keeps its tabs and selection), focus inside it stays, and an owner tracking it lets go (a tab moved out of its bar stops being a tab). `Add` now throws `ArgumentException`, changing nothing, for a UI root or popup layer, and for a live widget added into its own subtree or into a removed container. Before, the widget got a second, empty entity: the old one and its subtree stayed on screen at the old place, its handles still writing there, while the moved handle started bare. **What to update:** a game that re-added a populated container's children after `Add`ing it elsewhere should stop: they move with it, and re-adding them moves each to the end of its new parent. A game that relied on the old copy staying on screen adds a new widget for it instead. `Remove()` on a widget whose ancestor was already removed no longer runs its removal hooks.
- **Added: `Button.Selected` and `Button.SelectedColor`, a selected state.** A selected button rests on `SelectedColor` instead of `RestColor`, eased like hover and press on the unscaled clock; hover, press and the focus look show over it, and disabled wins. `SelectedColor` is a style field (themes, `ButtonSpec.SelectedColor`); `ButtonSpec.Selected` sets the state from content. The button never sets it itself. **What to update:** a list row or sidebar that swaps a button's `RestColor` and `HoverColor` to show the selected entry can set `Selected` instead.
- **Changed: the default selected colour of `ImageGrid`, `Table`, `TreeView` and the immediate `Selectable` is teal**, the same as `Button.SelectedColor`, and a selected immediate `Selectable` under the pointer fills a lighter teal `SrgbColor.ToLinear(0.33f, 0.62f, 0.62f)`, in place of the blue that matched the focus look. **What to update:** set `SelectedColor` on a grid, table or tree to `SrgbColor.ToLinear(0.30f, 0.45f, 0.65f, 1f)` to keep the old blue. The immediate `Selectable`'s fills have no setter, so its old blue (and its lighter hover blue) can't be kept.
- **Added: `TabBar` and `TabBarSpec`, tabs bound to panels.** `AddTab(text or button, panel)`, `SelectedIndex` (raises nothing), `OnChanged`, `Spacing`, `TabAt`, `PanelAt`. The selected tab is `Selected` and its panel `Visible`, the others hidden; click, Enter / Space and Left / Right on a focused tab select (Left / Right skip a tab that can't take focus). Only `AddTab` makes a tab: a button added by plain `Add` is an ordinary child. A tab whose button leaves the bar (`Remove()`, moved by an `Add`, or the bar's `Clear()`) is dropped at once and its panel hidden; reusing the button as a tab takes another `AddTab`. A removed bar drops its tabs only when re-added (also when a tab button is meanwhile added elsewhere), so `Clear()` it first to hide its panels; a bar moved with the container that holds it keeps its tabs. A theme styles it under the `TabBar` key. In content, a `TabBarSpec`'s `ButtonSpec` children are its tabs and `Panels` names each tab's panel by entity key (a bad key or count fails the load); attach `OnChanged` in code after `Find<TabBar>`. **What to update:** replace hand-built tab buttons that toggle panel visibility with a `TabBar`.
- **Added: a scrollbar on a multi-line `TextField`, `TextField.ShowScrollbar` and `ScrollbarWidth`.** Once the lines pass `MaxLines`, the field draws a vertical bar at its right edge in `ScrollView`'s colours (thumb length is viewport over content; dragging the thumb or pressing the track scrolls). A single-line field and a field under its maximum draw none. The bar overlays the field and does not narrow the wrapped lines. Scene content sets both as `"ShowScrollbar"` / `"ScrollbarWidth"` on a `TextFieldSpec`. **What to update:** set `PaddingRight` to `ScrollbarWidth` (8) on a multi-line field with a `MaxLines`, or set `ShowScrollbar = false` (in code or on the `TextFieldSpec`) to keep the old look.
- **Added: `Shape`, a retained mark widget (`ShapeKind` `Circle`, `Ring`, `Square`, `Tick`, `Triangle`).** `new Shape { Kind = ShapeKind.Ring, Color = ..., Size = new(13, 13) }` draws an anti-aliased mark with no font and no texture, laid out by its parent, cut by an enclosing `ScrollView` and moved when it scrolls. It has no intrinsic size (give it `Size` or a stretch anchor) and fills the largest whole-pixel square centred in its rect. `StrokeWidth` (default 2, scaled by the UI scale factor) sets the ring's and tick's stroke; `QuarterTurns` rotates it clockwise (the triangle points right at 0). `Color` is themable under the `Shape` style key and otherwise inherits an ancestor's text colour, as a `Label` does. A shape blocks the pointer as an `Image` does; inside a `Button` the pointer resolves to the button. A translucent tick is darker where its strokes overlap. **What to update:** nothing; replace glyph marks in a `Label` with a `Shape`.
- **Changed: `TreeView` expander marks and `Table` sort marks are triangles by default.** `TreeView.CollapsedMark` / `ExpandedMark` and `Table.AscendingMark` / `DescendingMark` are now `string?`, null by default, and null draws a filled triangle (tree: right and down; table: up and down, at the right of the sorted column's header). A string still draws that text as before. A tree's triangle takes a theme's `Label` colour when the theme's `Shape` style sets none, so a themed tree keeps its mark colour. **What to update:** a game that reads these properties gets null instead of the old default strings; a game that wants the old text marks sets the strings.

## 0.137.3

### Arcodiant.Empyrean.Ui

- **Added: `IUiLayoutPass` and `IUiRenderPass`, ordering handles for the UI's layout and render passes.** Name them in `AddInitDependency` to place a service against the passes: `services.AddInitDependency<IUiLayoutPass, MyService>()` runs `MyService` before layout, so widgets it builds or changes in `Update` are laid out and drawn the same frame. They are for ordering only and do not resolve from the container. A service that injects `IUiInput` and is named before layout is a dependency cycle, reported at startup. **What to update:** a service that builds UI and relies on landing before layout by accident of the sort can declare the edge.
- **Added: `Widget.Focus()` and `IUiService.ClearFocus()`, focus from code with no `IUiInput` dependency.** `widget.Focus()` has the same checks and effect as `IUiInput.Focus(widget)` (throws `ArgumentException` for an unrealised, hidden, disabled or non-focusable widget, scrolls into view, raises `FocusChanged`, obeys a modal scope, immediate); `IUiService.ClearFocus()` is `IUiInput.ClearFocus()`. Injecting `IUiInput` orders a service after the UI input and layout passes, so a service that also builds UI laid its changes out a frame late; these two calls add no ordering edge. `IUiInput.Focus` / `ClearFocus` are unchanged. **What to update:** a test double or wrapper that implements `IUiService` must add `ClearFocus()`; a UI-building service can drop its `IUiInput` injection for focus.
- **Documented and tested: a text-less `Button` built from child widgets.** A `Button` with empty `Text` and children (a row of labels, a drawn `Panel` strip, an `Image`) keeps its hover, press, focus and click over every child; `AGENTS.md` now says which children leave that intact and what takes the pointer away (a nested focusable, a sibling drawn over the button). **What to update:** nothing.

## 0.137.2

### Arcodiant.Empyrean.Ui

- **Added: `Widget.Tooltip`, `Widget.TooltipDelay` and `PopupLayer.AddTooltip`, a retained tooltip.** Assign a `Popup` from `IUiService.Popups` (`AddTooltip(text)` for text, any `Popup` for a subtree) and the engine shows it after the hover delay (default 0.5 s, unscaled clock), also after the same delay of visible keyboard or pad focus, placed below the widget at the pointer and clear of it, mirrored above or shifted to stay in the window. It hides when the pointer leaves, focus moves or a mouse button is pressed, or when `Tooltip` is replaced or cleared (setting the popup it already holds does nothing), and never takes the pointer or focus. `AddTooltip` styles its `Panel` and `Label` with theme variant `tooltip`. A widget with a tooltip now blocks the pointer like one with a background. **What to update:** replace a hand-rolled `OnHoverEnter` / `OnHoverExit` tooltip with `widget.Tooltip`; the engine owns the popup's `Visible`, `Anchor`, `Offset`, `KeepOnScreen` and `AnchorRect`.
- **Added: `IUiInput.AddShortcut(action, onFired, scope)`, keyboard shortcuts with a view or window scope.** A shortcut is an input action whose `KeyBinding` / `ChordBinding` entries are its chords (exact modifiers), so the bindings JSON, rebinding and a controls page apply. The innermost scope containing the focus wins, the press is consumed, and it fires while a `TextField` has focus, except the chords a field edits with (keys with no Ctrl / Alt / Super, Ctrl+A / C / X / V, caret and deletion keys). While a modal scope (a `Modal` container, an open `Menu`) is open in the focused widget's space (the main window's, with nothing focused), only shortcuts scoped inside it fire; window-scope shortcuts do not. A shortcut disposed before its callback runs does not fire. **What to update:** a game that reads chords raw from `IInputService` so a focused field cannot take them can register the action and call `AddShortcut` instead.
- **Added: a retained context menu (`Menu`, `MenuItem`, `Widget.ContextMenu`, `ContextMenuSpec`).** A `Menu` holds `MenuItem`s (label, optional shortcut text, enabled, `OnChosen` callback or `ChosenAction` UI action), `MenuItem.Separator()` and submenus (an item with `Items`). Set `widget.ContextMenu` to open it at the pointer on a right press over the widget, or below the focused widget (a `TextField` included) on the menu key or Shift+F10; a right press during a scrollbar drag opens none; `menu.Open(layer, position, anchorRect)` opens it from code (a menu bar drop-down, a dropdown list). While open it is a modal scope: Up / Down (wrapping, skipping disabled items), Home / End, Enter, Right / Left into and out of submenus, Escape closes the innermost level, and a press outside closes it all and is consumed. Menus and submenus flip to stay inside the window. Theme it with `Panel.menu`, `Button.menuItem`, `Label.menuShortcut` and `Panel.menuSeparator`; a theme without them logs a missing-style warning once per entry. `menu.OnClosed` runs on every close, including `Open` on an open menu; if that handler opens the menu again, its open stands. Bind a `MenuItem.Shortcut`'s key with `IUiInput.AddShortcut`. `ContextMenuSpec` authors one in scene content next to a widget spec; on an entity with no widget spec it fails the load. **What to update:** nothing; replace a hand-built right-click popup with a `Menu`.
- **Added: `TooltipSpec`, a tooltip in scene content.** Next to a widget spec, `"TooltipSpec": { "Text": "...", "Delay": 0.4, "Style": "tooltip" }` builds a text tooltip in the scene's popup layer and sets `Widget.Tooltip` and `TooltipDelay` at load; an empty `Text`, a negative `Delay` or an entity with no widget spec fails the load. **What to update:** nothing.

## 0.137.1

### Arcodiant.Empyrean

- **New: `TimeOptions.PaceDeterministicClock` (`Empyrean:Time:PaceDeterministicClock`), off by default.** With `FrameDeltaTime` set, the engine ignored `PaceToFixedStep`, `MaxFrameRate` and `IFramePacer.WaitForNextFrame`, so a headless host on the virtual surface ran flat out. Set this to honour them: under `PaceToFixedStep` each frame is held to at least `FrameDeltaTime` of wall time, under a cap at least `1 / MaxFrameRate`; a slow frame is not made up. Simulated time does not change, so captures stay reproducible. **What to update:** nothing by default. A host that sleeps every frame itself to pace a live virtual-surface run can set `PaceDeterministicClock` and `PaceToFixedStep` and drop its sleep. The warnings for an ignored `PaceToFixedStep` or cap now name the new key.

### Arcodiant.Empyrean.Dev

- **A run that ends on `--capture` holds the same number of frames every run.** The capture now completes on a known frame under the run's fixed frame clock, so the end-of-run hold is a fixed count rather than however long the PNG encode took.

### Arcodiant.Empyrean.Graphics

- **A capture completes on a known frame under the deterministic clock.** With `TimeOptions.FrameDeltaTime` set, `IScreenshotService.CaptureAsync` (file and pixel results) delivers on the frame thread when the capturing frame slot's fence is waited, so the task's `IsCompleted` is set during frame N + `FramesInFlight` for a capture of frame N, on every run, for code that checks it on the frame thread (for example in `Update`). An `await` continuation still resumes on the thread pool, so a script that awaits one capture before the next is not frame-exact; poll `IsCompleted` from the frame thread for a run that is reproducible to the byte, including a focused `TextField`'s blinking caret. A swapchain rebuild completes pending captures early, on the rebuild frame, which is still deterministic. The swizzle and PNG encode then cost frame-thread time on that frame. Without `FrameDeltaTime` delivery stays on the thread pool. Nothing to change in your code; drop any extra settle frames you added to make captures repeat.

## 0.137.0

### Arcodiant.Empyrean.Graphics

- **Added: scene text, the `TextSprite` component.** Text as an entity in a `Mode2D` scene: placed, rotated, scaled and parented through its transform, drawn by cameras whose `RenderLayerMask` it shares, only in an active scene. Properties: `Text`, `Font` (null is the built-in font), `Color`, `Align`, `Anchor` (`TextAnchor`: `Top`, `Middle`, `Baseline`, `Bottom`, the point of the block at the entity's position), `UnitsPerFontPixel`, `WrapWidth`, `RenderLayerMask` and `Style`. `default(TextSprite)` and `new TextSprite()` are the same value and draw white text in the default font. It sorts with blended sprites by effective `ZIndex` and, under `Camera.YSort`, by Y; a `Mode3D` camera and the overlay never draw it. One raster per glyph (twice the base size, in a separate mip-mapped atlas per face) serves any scale from 0.5x to 2x with no re-rasterising. A scene or archetype file places it as `"TextSprite"` (font by content path, `@size` optional; colours `{ "X", "Y", "Z", "W" }`). See `guides/scene-text.md` and `recipes/scene-text.md`. **What to update:** nothing; to use it, add the component beside a `Transform2D`. A callout that was a render-to-texture quad can become a `TextSprite`.
- **Added: styled text, `TextStyle`, `TextColorRun`, and `DrawText` overloads that take them.** `ITextRenderer.DrawText(text, pos, color, font, scale, align, in TextStyle)` and a ranged form `DrawText(text, start, length, ...)`. A `TextStyle` carries colour runs (`TextColorRun(Start, Length, Color)`, UTF-16 units, later run wins, clamped), an outline (`OutlineColor`, `OutlineWidth` 0 to 4 px at the text's scale; a wider value draws at 4 and logs a warning once) and a drop shadow (`ShadowColor`, `ShadowOffset`). Runs colour glyphs of one string laid out whole, so kerning and wrapping are those of the one-colour string; the run buffer is yours, read when the frame is written and not copied. Outline and shadow draw under the fill and each pixel blends once, so a fading string has no seams. `Measure` is unchanged: the outline and shadow overhang it. Both new overloads are default interface members that fall back to the unstyled overload, so a hand-written `ITextRenderer` compiles unchanged. Unstyled text renders as before, byte for byte. **What to update:** replace per-run `DrawText` splits and offset-copy outlines with a `TextStyle`; a custom `ITextRenderer` should implement the two overloads to draw the style.
- **Added: `GraphicsOptions.TextStencil` (default `false`).** Outlines and shadows need a stencil buffer; the option gives every preset a `Depth32FloatStencil8` scene depth and its overlay a stencil attachment. Without it, styled text draws its fill and colour runs and logs one warning naming the option; with it off every pipeline is composed exactly as before. `RenderPipelineContext` gains a trailing `TextStencil` parameter (default `false`) and a `SceneDepthFormat` member; a custom pipeline declares `TextureFormat.Depth32FloatStencil8` itself and passes `stencilOutput:` to `ImmediateRenderStage`. Change it at run time with `IRenderPipelineSystem.Rebuild()`. **What to update:** set it to outline or shadow text. It doubles the scene depth's texel size (8 bytes against 4). The `RenderPipelineContext` record's `Deconstruct` gains an element: recompile anything that constructs one, and add an element to a positional deconstruction.
- **Added: `TextureFormat.Depth32FloatStencil8`, `TextureUsage.StencilAttachment`, stencil render-stage support.** A render stage can attach, clear, test and write a stencil buffer: a `Depth32FloatStencil8` depth attachment binds depth and stencil, a colour stage can use the stencil alone, a depth resolve of such a texture resolves stencil by sample 0, and pipelines whose depth or stencil format has a stencil aspect take the stencil test, ops, masks and reference as dynamic state. `RenderStageInitContext.PassHasStencil` says whether a stage's pass has one. Start-up fails with a clear message on a device that cannot attach and sample the format. Nothing declares it unless `TextStencil` is on. **What to update:** nothing.
- **Added: `IGraphicsResourceManager.UpdateTextureRegion(texture, mipLevel, ...)` and `CreateTextureWithMips(...)`.** The first writes a region of one mip level of a texture (mipmapped or not); the second creates a texture from a caller-built mip chain, generating nothing. Both are default interface members that throw `NotSupportedException`, so a hand-written `IGraphicsResourceManager` compiles unchanged but throws on them until it implements them. **What to update:** nothing, unless you implement the interface by hand.
- **Scene text draws with the engine's fonts only:** a `TextSprite` draws with a TTF `Font` or the built-in font. A custom `IFont` is skipped, with one warning per entity. Overlay text is unchanged. **What to update:** nothing; give a `TextSprite` an engine font.
- **Changed: scene glyphs that do not fit the atlas are skipped, logged once per face.** At the 4096 cap a scene glyph is not drawn, is remembered so it is never rasterised again, and the first refusal per face logs an Error. See the glyph atlas budget in `recipes/hud-text.md`. **What to update:** nothing; budget the base size of a scene font (a 48 px face holds about 3980 glyphs of DejaVu Sans, a 24 px one all 6177).
- **Fixed: a Mode2D frame no longer allocates managed memory per frame.** `RenderPipeline.Execute` allocated 32 bytes every frame with occasional spikes up to 7.9 KB; a steady Mode2D frame now allocates nothing. **What to update:** nothing.
- **Changed: the fragment push-constant range of every scene pipeline is 128..196 bytes** (was 128..144), so styled scene text can push its outline block without rebinding sets. Frames are unchanged and no other shader reads the extra bytes. **What to update:** a pipeline of your own that shares the scene stage's pipeline layout is unaffected; one that hard-codes the layout's push ranges takes the new range.
- **Changed: a documented, stable order for Mode2D sprites at equal `ZIndex` without Y-sort.** On a Mode2D camera without `Camera.YSort`, draws at the same effective `ZIndex` now go: opaque and alpha-tested sprites, then a `TileMapLayer` of that ZIndex, then blended sprites; within the opaque group and within the blended group the higher entity id is in front (the later-created entity draws on top), every frame, whatever order the entities are stored in. Before, opaque ties fell to the order the scene's components happened to be stored in (re-adding a `MeshInstance` could flip them) and blended ties were unspecified. The opaque Mode2D bucket is now sorted too (it was drawn unsorted): one allocation-free sort of the camera's opaque Mode2D draws per camera per frame, by layer back to front, so opaque Mode2D draws no longer go in storage order. With `Camera.YSort` on nothing changes; entity id was already its last tie-break, so turning Y-sort on only adds Y and X ahead of it. Mode3D is unchanged. **What to update:** nothing, unless your game relied on storage order to put one equal-ZIndex sprite over another: the later-created one is now on top; give the sprite that must be in front a higher `ZIndex`.
- **Text colour alpha is the string's opacity.** The base colour's alpha (`Color.W` on a `TextSprite`, `color.W` to `DrawText`) now multiplies each colour run's alpha too, and so the outline and shadow; a `TextSprite` at W = 0 is culled, while overlay `DrawText` at W = 0 is still laid out and submitted and draws nothing visible. Outline-only text with a transparent fill is not supported. **What to update:** fade a styled string by writing the base alpha alone, not its runs; give hollow text a visible fill.
- **An outline needs a visible colour.** `TextStyle.HasOutline` is true only when `OutlineWidth > 0` and `OutlineColor.W > 0`, as the shadow already was; a width with the default transparent colour is unstyled and draws in the plain batch. **What to update:** set `OutlineColor` with any `OutlineWidth`.
- **A stencil attachment must be `Depth32FloatStencil8`.** Building a render stage that declares a `TextureUsage.StencilAttachment` of any other format throws, naming the format. **What to update:** declare the stencil texture as `TextureFormat.Depth32FloatStencil8`.
- **A stage's depth and stencil are one image.** Building a stage whose depth and stencil uses name two different textures throws. **What to update:** attach depth and stencil from the same `Depth32FloatStencil8` texture.

### Arcodiant.Empyrean.Ui

- **Added: `Label.TextStyle`, colour runs, outline and shadow on a retained label.** `Label.TextStyle` is a `TextStyle` (from `Empyrean.Graphics`; the property is `TextStyle` because `Widget.Style` is the theme variant name). Runs index `Text` in UTF-16 units, colour glyphs without changing layout, and survive `Wrap`, `Overflow`, `MaxLines` and every `Align`; a run split by a line break keeps its colour on both lines; `Label.Color` colours the characters outside every run. The ellipsis takes the colour of the last visible character (`Label.Color` when none is visible) and is drawn unstyled. Outline and shadow draw when `GraphicsOptions.TextStencil` is on. The style is not themed. A label with no style draws exactly as before. **What to update:** nothing; to colour key words, set `label.TextStyle` with a run array you keep (it is read when the frame is written, not copied). Replace a row of single-colour labels or an offset-copy outline with it.
- **Added: `LabelSpec` outline and shadow fields** `OutlineColor`, `OutlineWidth`, `ShadowOffset`, `ShadowColor` (all optional; colours are UI colours such as `"#000000"`), applied onto `Label.TextStyle`. Colour runs have no spec form: set them in code. **What to update:** nothing.
- **A label's outline width and shadow offset scale with the UI scale factor.** `TextStyle.OutlineWidth` and `ShadowOffset` on a `Label` (and the `LabelSpec` fields) are UI pixels, multiplied by the scale like padding. **What to update:** give them in UI pixels; at a scale other than 1, divide a width tuned in screen pixels by the scale.
- **The ellipsis of an outlined or shadowed label is outlined and shadowed too.** It keeps the colour of the last visible character. **What to update:** nothing.

## 0.136.0

### Arcodiant.Empyrean.Graphics

- **Added: streamed texture sets.** `ITextureStreamer` (registered by `AddEmpyreanGraphicsCore` and the headless core) creates a `StreamedTextureSet<TKey>` from `StreamedTextureOptions` (`ByteBudget`, 256 MiB; `MaxDecodesInFlight`, 4; `Srgb`; `GenerateMipmaps`; `Sampler`). Call `Use(key, decode)` every frame for each texture wanted that frame: an unknown key decodes on `IJobScheduler`, uploads through the upload queue, and reads `null` until ready; textures not used in the frame just ended are destroyed least recently used first while the set is over its budget. The value `Use` returns is valid for the current frame only. `Forget`, `Clear` and `Dispose` cancel decodes and destroy textures, at the start of the next frame, so a draw already queued this frame stays valid; a decode whose key was not used in the frame just ended is cancelled, and keeps its `MaxDecodesInFlight` slot (and its place in `PendingCount`) until it returns. **What to update:** nothing; see `guides/streamed-textures.md`.
- **Changed: depends on `Arcodiant.Vulkan` 0.7.0** (was 0.6.0), which adds the GLFW standard-cursor entry points. **What to update:** a feed that restores Empyrean packages must provide `Arcodiant.Vulkan` 0.7.0.
- **Documented: releasing a `LoadTexture(byte[])` texture.** Never destroy it; loaded inside an `IAssetHolder` scope, disposing the holder destroys it and drops its cache entry. See `guides/resource-lifetime.md`.

### Arcodiant.Empyrean.Input

- **Added: `IInputService.CursorShape`.** The mouse cursor's shape over the window: `CursorShape.Arrow` (the default), `IBeam`, `Crosshair`, `Hand`, `ResizeHorizontal` or `ResizeVertical`. It is stored with no window and applied once one exists; setting the current value does nothing. **What to update:** a custom `IInputService` implementation must add the property; nothing else.

### Arcodiant.Empyrean.Ui

- **`Table`: drag a column's width, and scroll sideways.** A `Resizable` column (default true) has a `GripWidth`-wide grip at the right of its header; a drag sets the column's `Width` (not below `MinWidth`) and makes it fixed, and `OnColumnResized` is called with the column when the drag ends. A table whose columns need more than its width scrolls its header and rows sideways together; the vertical scrollbar sits at the right edge of the columns and scrolls with them. Left and Right on a focused table scroll by 40 pixels; the rows end above the horizontal bar. The table takes focus as itself, as a tree does: `IUiInput.Focus(table)`, `IsFocused`, `DefaultFocus` and focus restore name the table.
- **`Table`: column headers, sortable columns, virtualised rows and a selected row.** Add `TableColumn`s (`Width` or
  `Flex`, `MinWidth`, `Sortable`, a `CellTemplate` per row index) to `Columns`, set `RowCount`, and call `Refresh()`.
  A press on a sortable header sets `Sort` (ascending, then descending) and raises `OnSortRequested`; the table
  sorts nothing, so the game sorts its data and calls `Refresh()`. Only the rows near the view hold widgets. Up,
  Down, Home, End, PageUp, PageDown and Enter work with `SelectedRow`, `OnSelectionChanged`, `OnRowClicked` and
  `OnActivated`. See the table guide.
- **`TreeView`: a virtualised tree with expand and collapse, a selected node and keyboard navigation.** Add
  `TreeNode`s to `tree.Root`; `Expand`, `Collapse`, `SelectedNode`, `ScrollIntoView`, `OnSelectionChanged`,
  `OnActivated` and `OnRowClicked` (for timing a double-click). `HasChildren` plus `OnExpanding` loads children
  lazily; `RowTemplate`, `CollapsedMark` and `ExpandedMark` replace the row content and the marks. Node edits show
  after `Refresh()`. See the tree view guide.
- **`ImageGrid`: a virtualised grid of thumbnails.** Set `ItemCount`, `CellSize` (and `CaptionHeight`, `CaptionTemplate`) and an
  `ImageSource(index, token)` that decodes off the frame thread; the grid wraps to its width, builds only the lines near the view,
  streams each visible cell's texture through a `StreamedTextureSet<int>` (its own, or one you share through `Textures`) and releases
  it out of view. One selected item with the arrow, Home, End and page keys, `OnSelectionChanged`, `OnActivated`, `OnItemClicked`,
  `Refresh()` and `ScrollIntoView`. Call `Dispose()` on a grid that owns its set when you remove it. See the image grid guide.
- **`Image.Texture = null` now stops the image drawing.** It used to leave the previous texture drawing. **What to update:** nothing, unless you cleared `Texture` while a replacement loads and relied on the old image staying up: keep the old texture set until the new one is ready (or hide the image with `Visible = false`).
- **`Widget.Cursor`: a mouse cursor shape per widget.** Set `Cursor` to a `CursorShape` and the UI shows it while the
  pointer is over the widget (or an ancestor-or-self of the topmost widget under it that names one), and for as long as a
  press that began on it is held, even off the widget. `SplitPane`'s handle shows a resize cursor. The UI sets
  `IInputService.CursorShape` only when the wanted shape changes, back to `Arrow` when none is wanted. **What to
  update:** nothing.
- **`SplitPane`: two regions with a draggable handle between them.** `new SplitPane(SplitOrientation.Horizontal)`
  puts content in `First` and `Second` (panels), with a minimum per side (`MinFirst`, `MinSecond`), a `Position`
  the game can read, set and persist (`SplitSizing.Ratio`, or the length of the fixed pane under `FixedFirst` /
  `FixedSecond`), keyboard control (arrows by `KeyStep`, Home and End to the minimums) and `OnPositionChanged`.
  Panes do not clip. See the split panes guide.

## 0.135.1

### Arcodiant.Empyrean.Ui

- **`ContainerWidget.Modal` (and `PanelSpec.Modal`): a modal focus scope.** While a container with
  `Modal = true` is shown in an active scene, its space's focus ring (Tab, arrows, the pad, Enter / Space)
  and pointer (hover, click, slider drag, wheel, pointer events) are confined to its subtree plus its scene's
  popup layer, and `Focus` on a widget outside it is ignored. After non-pointer input (a key, the pad, a
  navigation verb), opening focuses its `DefaultFocus` widget or first focusable (unless `Focus` already put
  focus inside it) and closing returns focus to the widget focused before (unless the game focused another
  widget outside it); after mouse input neither happens. Scopes nest (the one drawn last wins) and win
  over every other scene in the space, including one activated later. Out-of-scope UI under the pointer still
  sets `IsPointerOverUi`, `WasClickConsumed` and `WasScrollConsumed`. With no modal shown nothing changes.
  **What to update:** drop any hand-rolled focus or hover blocking behind a pause menu or dialog and set
  `Modal = true` on its container; keep a focus restore of your own only for a dialog closed by the mouse.

## 0.135.0

### Arcodiant.Empyrean.Graphics

- **Changed: subsurface materials on the first-person view layer are now scattered in screen space by default.** On any `StandardHdr*` preset, raster or ray-traced, a game that sets `GraphicsOptions.ViewLayerTag` and draws subsurface materials on that layer now gets a screen-space scatter on them, in place of the pre-integrated term: the diffuse lighting is blurred with the material's own profile, depth-aware, and added back, which keeps knuckles, finger edges and shadow lines soft at arm's length. Specular, reflections, thin-part transmission and emission stay sharp. The switch is the new `StandardHdrOptions.SubsurfaceScatter`, a `SubsurfaceScatterCoverage`: `ViewLayer` (the default), `ViewLayerAndWorld` (the opaque world pass too) and `None` (the previous look). A game with no `ViewLayerTag` composes exactly what it did before under the default or `None`; with `ViewLayerAndWorld` it composes the split and the scatter stage for the world pass alone. **What to update:** nothing to get the new look; to keep the old one, pass `new StandardHdrOptions { SubsurfaceScatter = SubsurfaceScatterCoverage.None }` to the preset; to scatter world characters too, pass `ViewLayerAndWorld`. Change it at run time by changing what your `UseRenderPipeline` configurator reads and calling `IRenderPipelineSystem.Rebuild()`. Re-pin any golden image of a view layer with subsurface materials. See `guides/screen-space-subsurface.md` and `recipes/first-person-subsurface-arms.md`.
- **Changed: engine-reserved material flag bits now start at 21.** On every preset, whether or not a split is composed, bit 21 of a material's flags is cleared on every draw, and set on a draw in a covered pass's blended bucket, so a consumer fragment variant that compares `input.materialFlags` as a whole word sees it only then. **What to update:** keep custom flag bits below 21; nothing otherwise.
- **Added: what a callback sees.** With the world covered, `AfterOpaque` and `Effects` callbacks reading `StandardHdrTargets.Hdr` see a covered surface without its diffuse; `AfterBloom`, `FinalStage` and `StandardHdrTargets.JitteredHdr` see the scattered result. **What to update:** nothing under the default; a custom stage that reads the colour early and opts the world in accounts for it.
- **Cost and memory.** On an RTX 5070 Ti at 1920x1080, the stage costs about 0.42 ms on a flat full-screen surface, 0.50 ms on a sloped one and 1.05 ms on a steep washboard built to defeat the shared-tap kernel (the per-pixel path is expected there, not observed); about 1.01 ms on the per-pixel kernel that a device without 32 to 64 lane subgroups runs; the whole feature at 4x MSAA costs 0.54 to 1.16 ms, and a view layer with no subsurface material about 0.02 ms (all with skin filling the screen at the 128 pixel radius cap). A covered pass allocates three split targets, about 32 MB at 1x; at 4x MSAA the multisampled split is about 127 MiB and its three single-sampled resolve targets add about 32 MiB, about 158 MiB in all. With TAA off the scatter uses a fixed 32-tap spiral (deterministic); with TAA on the taps rotate per pixel and per frame.
- **Known limits.** The view layer's camera sets the scatter radius whenever the view layer is covered, so under `ViewLayerAndWorld` world skin scatters at the view camera's scale, off by the ratio of the two fields of view. One camera sets the radius for the whole frame: the first perspective camera under the view layer's tag, or, when none with that tag is drawn, the first perspective world camera; other cameras and depth layers scatter at its scale (about 1.21 times for a 60 against a 70 degree camera under `ViewLayerAndWorld`). With no perspective camera, covered skin is lit but not scattered. A subsurface material drawn in a covered pass's blended bucket (its mesh's main material is Blended or Additive), consumer fragment variants, `Standard`, `PixelView` and traced hits keep the pre-integrated term; a blended draw dims the scatter of skin behind it by one minus its alpha, opaque draws (a consumer variant's included, at the cost of one extra draw) hide the skin behind them, and a blended consumer variant or an additive draw cannot dim it. Under `ViewLayerAndWorld`, a world `Cutout` particle clears the split where it draws, a `Weighted` particle dims the skin behind it by one minus its alpha, and an `Additive` one leaves it alone. In a mesh whose main material is opaque, a subsurface submesh, LOD level or batch submesh is scattered, even one flagged Blended or Additive (its colour alpha still follows its own material), and any other clears the split; where the main material is Blended or Additive, an opaque skin submesh keeps its diffuse in colour and is not scattered. A consumer `AfterOpaque` or `Effects` stage that draws opaque geometry over covered skin leaves the skin's split beneath it, so scattered light is added onto that geometry; an opaque consumer variant's covering draw matches the variant's depth as observed on one driver, not by a guarantee, and a variant that writes its own depth is not cleared. Under MSAA the split's diffuse, depth and profile resolve from the first covered sample. Where a device lacks 32 to 64 lane subgroups with the needed operations, a per-pixel kernel with the same output runs. There is no public way to show the split or to scatter in part of the frame.

## 0.134.1

### Arcodiant.Empyrean.Input

- **Added: `IClipboard.GetImagePng()` and `IClipboard.HasImage()`.** `GetImagePng()` returns the clipboard's image as PNG-encoded bytes, or `null` when it holds none; `HasImage()` says whether one is there without reading it. Both are default interface members (returning `null` / `false`), read on the frame thread like `GetText()`. There is no call to set an image. **What to update:** nothing; a custom `IClipboard` keeps compiling and reports no image until it overrides them. A game that read the clipboard's image through its own OS interop can delete that and call `GetImagePng()`.

### Arcodiant.Empyrean.Input.Glfw

- **Added: the clipboard's image on Windows.** The `IClipboard` that `AddEmpyreanInputGlfw()` registers implements `GetImagePng()` and `HasImage()`: the registered `PNG` format is returned as it is (alpha kept), else the clipboard's bitmap (24- or 32-bit, `BI_RGB` or `BI_BITFIELDS`, either row order) is re-encoded as PNG. A 32-bit bitmap whose alpha bytes are all zero (a Print Screen capture) comes back opaque. A clipboard another process is holding is retried once, then reported as no image. On Linux and macOS both members report no image. **What to update:** nothing.

## 0.134.0

### Arcodiant.Empyrean

- **`IHierarchyManager.GetChildrenOf` no longer allocates for an entity with no children. Nothing to update.** It
  used to build a new empty list on every such call (32 bytes), which a per-frame walk of a tree paid once per leaf.
  It now returns one shared empty list. As before, treat the returned list as read-only.

### Arcodiant.Empyrean.Graphics

- **New: `ScreenRect.Inset(left, top, right, bottom)`**, an overload beside `Inset(float)` that shrinks a rect by a
  different amount on each side. Sizes are not clamped.

### Arcodiant.Empyrean.Ui

- **Buttons and focus in a virtualised list no longer cost a scan of every row each frame. Nothing to update.** The
  button pass steps the buttons laid out this frame and the ones still hovered, pressed, focused or easing, and the
  input pass no longer reads every focusable widget each frame (a Tab or arrow press still does, once). A frame of a
  list of 20,000 rows costs what a list of 100 does. A button at rest that layout did not arrange (in a row out of view,
  under a hidden widget, in an inactive scene, in no root's tree) is not stepped: when it is arranged again it shows its
  rest or disabled look at once instead of easing. A button that is hovered, pressed, focused or easing keeps its look
  while its scene is inactive, and eases on from there when the scene returns. Hover, press, click and focus events and their order are
  unchanged. Filling a virtualised list in one frame is also about twice as fast in layout.
- **A steady UI frame no longer allocates in layout. Nothing to update.** Layout used to allocate 32 bytes for every
  widget without children that it arranged, every frame (in one measurement 5.6 KB a frame for a plain list of a hundred rows and 0.8 KB
  for a virtualised one). A tree that does not change now lays out with no allocation, virtualised or not.
- **New: `ScrollView.Virtualise`, opt-in, for a list whose per-frame cost follows the rows in view and not the rows it
  holds.** Set `Virtualise = true` on a vertical `ScrollView` (or `"Virtualise": true` in a `ScrollViewSpec`). The rows
  stay ordinary children, added and removed as before. Each frame the view measures, arranges, draws and hit-tests only
  the rows in its viewport plus half a viewport above and below; an unchanged wrapped label among them costs one cache
  probe. Every other row keeps the height it had when it was last in that range, or an estimate if it never was. A view
  that does not set it lays out exactly as before.
  - `EstimatedRowHeight` (`float?`, default `null`, also on the spec) is the height given to each row before any row has
    been measured. After that the estimate is the mean of the measured heights.
  - `MeasuredRowCount` and `RowHeightEstimate` are read-only and report, as of the last layout, how many rows hold a
    height measured at the view's current width and the height an unmeasured row is given. Both are 0 on a plain view.
  - `ContentExtent`, `MaxScrollOffset` and the scrollbar thumb are approximate while rows are unmeasured, and settle as
    rows come into range.
  - **A virtualised view holds its position as a row, not as a pixel offset.** What is in view stays where it is when
    a height above it is corrected, when the view's width or the UI scale changes (the row at the top stays at the top,
    at the same fraction of its new height) and when rows above it are removed. `ScrollOffset` is derived from that row
    each layout, so on a virtualised view it can change from frame to frame while nothing on screen moves: do not
    compare it between frames to detect a scroll. Setting `ScrollOffset`, `ScrollTo`, the wheel and the gamepad still
    work in pixels; a value set from code lands on the row found from the heights known and estimated at that moment.
  - **A virtualised view at its end stays at its end.** After a layout that leaves it at `MaxScrollOffset` (with content
    that overflows), rows added at the end are in view at the end on the next frame, at a cost that does not depend on
    how many rows the view holds. Scrolling up, or setting an offset short of the end, releases it; setting
    `ScrollOffset` past the end holds it again. A view whose content fits is not held, so a list filled from empty
    stays at its top.
  - Each frame a virtualised view also measures up to 32 rows outside the ones in view, outward from the view, until
    every row has a measured height at the current width. `ContentExtent` and the thumb settle within about a second
    on a list of 20,000 rows and are exact once `MeasuredRowCount` reaches the row count; after that it costs nothing.
  - A change to a row out of range (its text, its `Visible`, a child added to it) takes effect when the row is next
    reached, so the rows after it move then and not before.
  - A row out of range is not arranged. Its `ScreenRect` is the last one it had and is not valid while the row is out
    of view; it is not drawn or hit, and a child moved out of it by `Offset` is not either.
  - Vertical only. On a view with `Direction = StackDirection.Horizontal` it is ignored, with one warning in the log,
    and the view lays out as a plain one.
  - Give a virtualised view its width (an explicit `Size.X` or a stretch anchor). Left to size to its rows, it takes
    the width of the widest row in range as of the previous layout.
  - A row added at the end, or a widget added under a row out of range, after the frame's layout does not make the
    view's draw and hit-test walk every row that frame.
- **A scrollbar over a virtualised `ScrollView` works on the estimated extent. Nothing to update.** The thumb is sized
  from the estimated content, dragging it or clicking the track lands on the row the estimate puts there with rows
  drawn in every frame, and the thumb stays under the pointer while the estimate is corrected. A plain view is unchanged.
- **New: `ScrollView.ScrollIntoView(Widget row)` and `ScrollView.IsInView(Widget row)`.** `ScrollIntoView` scrolls the
  view by the least distance that puts the row in view, at the next layout: nothing if it is already fully in view,
  otherwise its near edge goes to the edge of the viewport (its top if the row is taller than the viewport). Pass a
  child of the view or any widget inside one; a widget that is not under the view throws `ArgumentException`. It works
  on any `ScrollView`. On a virtualised one (`Virtualise = true`) it reaches any row, measured or not: a row the last
  layout left out comes to the top of the viewport if it is above, and to the bottom if it is below and the rows just
  above it have been measured (to the top otherwise). A row whose content changed while it was out of view is placed by
  its old height in that layout and brought fully into view in the next frame. `IsInView` is true when the row was arranged by the last layout,
  is shown, and overlaps the viewport. Use it before reading `ScreenRect` of a row: a row out of view keeps the last
  rect it had, and on a virtualised view that rect is not valid while the row is out of view. If you scrolled to a row
  by working out a `ScrollOffset` from row heights, call `ScrollIntoView` instead.
- **Keyboard and gamepad focus reaches every row of a virtualised `ScrollView`.** Tab, Shift+Tab, the arrows and a
  gamepad move focus onto a focusable in a row out of view, and the layout that follows shows that row: at the top of
  the viewport for a step forward, at the bottom for a step back (at the top when the rows above it are not measured
  yet). `IUiInput.Focus(widget)` on such a row does the same. If the focused widget is still partly out of view (a
  row taller than the viewport), the next frame brings it fully in. Nothing to change.
- **Cheaper long `ScrollView` lists, with no API change and nothing to update.** Three changes, none of which moves a
  rect, a draw, a hit or the focus order:
  - Layout keeps the measured size of each label that wraps, ellipsizes or caps its lines, against the text, width,
    scale, font and flags it was measured for, and breaks the text again only when one of them changes.
  - Drawing visits only the rows of a scroll view that can show: layout records, per view, the range of rows with any
    widget under them reaching the viewport (a child moved out of its row by `Offset` counts for its row).
  - Hit-testing (`IUiInput.WidgetAt`, hover, click and wheel routing) visits the same range, and none of a view's rows
    for a point outside the view.

  A view that does not set `Virtualise` still measures and arranges every row every frame, so a list's cost still grows with the rows it holds, at a
  smaller constant. Measured per idle frame on the CPU side (layout, input and draw submission; a Release build, one
  desktop machine, the built-in 8 by 16 font metrics), a 730 by 500 view of wrapped labels scrolled to its middle:

  | Rows | Before | After | Layout | Input | Draw | One hit-test |
  |---|---|---|---|---|---|---|
  | 100 | 0.38 ms | 0.22 ms | 265 to 156 us | 79 to 43 us | 36 to 19 us | 17.5 to 3.3 us |
  | 2,000 | 6.7 ms | 3.2 ms | 5,060 to 3,040 us | 1,170 to 143 us | 500 to 8 us | 340 to 1.9 us |

  On a view that does not set `Virtualise`, a widget added under it after the frame's layout is drawn that frame exactly as before (the view is walked
  whole until its next layout).
- **New: `ScrollView.ScrollTo(float offset)`, opt-in, a scroll position from code that waits for a layout in which
  it is valid.** `ScrollOffset` is unchanged: layout clamps it every frame, so one layout in which the content still
  fits (a transient size while a tree settles) resets it to 0 for good. `ScrollTo` holds the request through such
  layouts, applies it (clamped to `0..MaxScrollOffset`) at the first layout in which the content overflows, and then
  ends. It ends earlier on a user scroll (wheel, gamepad, thumb drag, track page) or a focus move by Tab, the arrows
  or a gamepad; a `Focus()` call from code does not end it, and setting `ScrollOffset` cancels it. A view that does
  not call it behaves exactly as before. **What to update:** nothing; use `ScrollTo` where a restored position is lost
  to an early layout.
- **New: per-side padding.** `ContainerWidget` and `TextField` gain `PaddingLeft`, `PaddingTop`, `PaddingRight`
  and `PaddingBottom` (`float?`), each falling back to `Padding` when `null`; `UiLayout` content takes the same four
  optional keys beside `Padding`. Setting `Padding` leaves the per-side values as they are. Themes still style
  `Padding` only. A single `Padding` lays out, draws and hit-tests exactly as before; `Slider` ignores the
  per-side values. **ScrollView scrollbar:** pad the view on the bar's side by `ScrollbarWidth`
  (`PaddingRight`, or `PaddingBottom` for a horizontal view) and the rows, and a wrapped label in them, end at the
  bar's inner edge, with the bar drawn in the padding. The strip is reserved while the bar is hidden too.
  **What to update:** nothing; replace an end-padding workaround inside rows with the view's padding if you like.
- **New: `Widget.FlexBasis` (and `UiLayout.FlexBasis` in scene content), opt-in, so a flex child can shrink below
  its content.** `FlexBasis.Content`, the default, lays out exactly as before. `FlexBasis.Zero` (CSS `flex: 1 1 0`)
  makes a `Flex` child of a horizontal stack take its weight's share of the width left after the fixed children
  and spacing, resolved in measure, so an `Ellipsis` label in it is cut at that width instead of pushing its
  siblings out, a wrapped label under it wraps at its real width and its height reaches the stack, a multi-line
  `TextField` measures its height at the width it is drawn at, and equal-weight flex siblings end at equal widths
  whatever their content. **What to update:** replace the `Size = new Vector2(1, 0)` workaround on a flex child
  with `FlexBasis = FlexBasis.Zero`. A row whose own width is not known from above still sizes to its content.
- **Changed: Tab order is the order of the widgets in the tree.** Tab, Shift+Tab and the ring steps of the arrows and
  a gamepad now visit focusable widgets depth first in tree order, roots in draw order. Before, they followed the
  order the widgets were created in, which is the same until a focusable is added under an earlier container after
  later ones exist, or a widget is removed and another added: a button added to the first row of a list was reached
  after the last row's. If a screen relied on creation order for its Tab order, order the widgets in the tree instead.
  A screen built top to bottom and not edited afterwards is unchanged.

## 0.133.4

### Arcodiant.Empyrean.Graphics

- **Added: `IWindow.FilesDropped` (`event Action<FileDrop>`).** Raised on the frame thread, in the window service's update, when the person drops files or folders from the operating system on the window. `FileDrop` carries `Paths` and the pointer `Position` in window pixels; pass it to `IUiInput.WidgetAt` to name the widget under the drop. A default interface member (inert), so an existing `IWindow` implementation keeps compiling. **What to update:** nothing; subscribe to it to accept drops.
- **Added: `IFileDialogService`, the operating system's open-file (one or several), save-file and pick-folder dialogs,** owned by an `IWindow`, with a title, a start folder and name filters (`FileDialogFilter`). A call returns a `FileDialogRequest` at once (`Status`, `Paths`, `Path`, `Error`, `OnComplete`) and the frame loop keeps running; the answer is delivered on the frame thread in the service's `Update`. One dialog at a time; a filter that is null or has no patterns completes the request as `Failed`. The native backend is Windows only and comes with the windowed host in `Arcodiant.Empyrean.Hosting.Glfw`; elsewhere `IsSupported` is false and requests complete as `Unsupported`. The virtual surface registers `IVirtualFileDialogService`, a fake a test answers. Recipe: `recipes/file-dialogs.md`. **What to update:** nothing; inject it to show a dialog.
- **Added: `IWindow.SetTitle(string)`,** to change the window title after creation, for example to show a count in the taskbar. `IWindow.Title` reads the new value at once and the native title bar follows on the next window update; setting the title it already has costs nothing. A default interface member that does nothing, so an existing `IWindow` implementation keeps compiling; the virtual window stores the title. **What to update:** nothing.
- **Added: `IWindow.IsFocused` and `IWindow.FocusChanged`:** whether the window has input focus, and an event raised on the frame thread when it changes. Default interface members (`true`, and an inert event), so an existing `IWindow` implementation keeps compiling; the virtual window is always focused. **What to update:** nothing.
- **Added: `IWindow.Position` and `IWindow.Moved`:** the window's client-area top-left on the virtual desktop, read once per frame (a minimised window keeps its last position), and an event raised on the frame thread when it changes. Read-only; place the window through `IDisplayService.Apply`. Default interface members (`(0, 0)`, and an inert event), so an existing `IWindow` implementation keeps compiling. **What to update:** nothing.
- **Added: `IWindow.MinSize`, `MaxSize`, `SetSizeLimits(min, max)` and `FrameSize`, and `GraphicsOptions.MinWindowWidth` / `MinWindowHeight` / `MaxWindowWidth` / `MaxWindowHeight`:** the smallest and largest client size the person can resize the window to (a `0` is no limit on that axis; both set in one call, as the windowing system does), and the thickness of the window frame (left, top, right, bottom) so a size can be held to a monitor's work area less the frame. The options set the starting limits; a `SetSizeLimits` call made before the window exists wins over them. `FrameSize` is read once per frame and is all zero for a borderless window. The virtual window has no limits and no frame. Default interface members (no limits, zero frame), so an existing `IWindow` implementation keeps compiling. **What to update:** nothing.
- **Added: `IDisplayService.WindowMonitor` and `IDisplayService.WindowMonitorChanged`:** the monitor the window is on now (largest overlap of its client rectangle with `MonitorInfo.Bounds`, else the nearest monitor), and an event when it changes, including a move between two monitors at the same content scale, which raises no `ContentScaleChanged`. `Current.Monitor` stays the monitor last applied. Both are default interface members, so an existing implementation keeps compiling. **What to update:** nothing.
- **Changed: depends on `Arcodiant.Vulkan` 0.6.0** (was 0.4.0), which adds the GLFW title, size-limit, frame-size, file-drop and native-window entry points. **What to update:** a feed that restores Empyrean packages must provide `Arcodiant.Vulkan` 0.6.0.

### Arcodiant.Empyrean.Hosting.Glfw

- **Changed: the windowed host registers a native `IFileDialogService`.** The windowed composition (`UseGlfwHost()`, and `UseStandardHost()` with the virtual surface off) now registers the Windows shell's open-file, save-file and pick-folder dialogs, owned by the window and shown on a thread of their own so the frame loop keeps running, where it registered none and the inert default answered every request as `Unsupported`. Off Windows it reports `IsSupported == false`. A composition on a bare `ServiceCollection` (`AddEmpyreanGraphicsCore()` alone) still gets the inert default. **What to update:** nothing. An `IFileDialogService` of your own registered through `ConfigureServices` still takes the slot, because the host's registration is an engine default and the first registration wins; drop yours if it only stood in for the missing native dialogs.

## 0.133.3

### Arcodiant.Empyrean.Ui

- **Changed: a popup takes the mouse wheel from the scroll views and multi-line text fields under it.** Wheel
  routing now follows the pointer's topmost order, as clicks do: a view or field that a popup (or any widget that
  blocks the pointer) covers at the cursor no longer scrolls, and a wheel over a popup's surface that nothing in
  the popup takes sets `WasScrollConsumed`. The pad's right-stick scroll with nothing focused follows the same
  rule. During a scrollbar thumb drag the wheel still scrolls the view under the cursor and always sets
  `WasScrollConsumed`. **What to update:** drop any workaround that froze the scroll views behind an overlay
  while it was open. `WasScrollConsumed` is the gate for world input only: code that reads the wheel for its
  own popup's content (zooming an image viewer) and gates on `!WasScrollConsumed` now gets nothing over the
  popup; compare `IUiInput.WidgetUnderCursor` with the widget the wheel is meant for instead (the deepest widget
  drawn at the pointer, such as the image inside the popup, not the popup's container).
- **`Stack.Wrap` and `Stack.LineSpacing`.** A wrapping stack starts a new row (horizontal) or column (vertical)
  when the next child would run past the main axis, with `LineSpacing` between lines (unset: `Spacing`). A
  horizontal wrapping row measures the height of its rows at the width it is given, so it sizes correctly in a
  vertical stack or `ScrollView`. A width change only moves the existing widgets. `StackSpec` gains `Wrap` and
  `LineSpacing`. Nothing to update: `Wrap` is off by default.
- **Added: `Button.FocusPolicy` and `Slider.FocusPolicy`** (`UiFocusPolicy`; also `FocusPolicy` on `ButtonSpec` /
  `SliderSpec`). `NavigationOnly` keeps the pointer from focusing the widget (hover or click), so Enter / Space can't
  press a button that merely appeared under the cursor; Tab, arrows, the pad and `IUiInput.Focus` still reach it, with
  the focus look. `Never` leaves it out of the focus ring. The default `Hover` keeps today's behaviour. **What to
  update:** a button you moved to `OnClickAt` and stripped of its focus tint so a stray key couldn't press it can go
  back to `OnClick` with `FocusPolicy = UiFocusPolicy.NavigationOnly`, and is keyboard-reachable again.

## 0.133.2

### Arcodiant.Empyrean.Graphics

- **Changed: the window appears with its first rendered frame.** The windowed host now creates the GLFW window hidden, applies the start-up display settings to it while hidden, and shows it once the first frame has presented (on Windows; on other platforms, just before the first frame's present is made, so a frame loop on the thread that created the window never presents to a hidden surface), so no blank window flashes up or visibly moves and resizes at start-up. It takes keyboard focus when shown, as before, but now after the input source is listening: raw input subscribers (`IRawInputSource`, a recorded-input capture) receive a window-focus-gained event, and a cursor-enter event if the cursor is over the window, in the first frames, where before start-up raised none. The engine's own input state ignores it. A long load before the frame loop now shows no window until it ends. If no frame has presented after 60 frame-loop iterations or 2 seconds from the loop's first iteration, the window is shown anyway and warning 2188 is logged. The window is only ever shown from the thread that created it, so a frame loop run on a different thread from `IGameLoop.Initialise` leaves the window hidden for the whole run, the 60-iteration fallback included, and logs warning 2189 once, rather than blocking on a show the window's own thread must handle. Off Windows, such a loop's presents go to the hidden surface and may block (this is unverified). **What to update:** run the frame loop on the thread that runs `IGameLoop.Initialise` (the thread that creates the window), as the standard host does; a loop on another thread now gets a window that is never shown. Ignore or filter a focus-gained or cursor-enter raw event at start-up if your code reacts to them. Nothing else, unless your code assumed the window is visible during start-up (a splash drawn by other means, or a check of the GLFW visible attribute before the first frame).
- **Changed: depends on `Arcodiant.Vulkan` 0.4.0** (was 0.3.2), which adds the GLFW show/hide entry points. **What to update:** a feed that restores Empyrean packages must provide `Arcodiant.Vulkan` 0.4.0.

## 0.133.1

### Arcodiant.Empyrean

- **New: `AddEmpyreanContentHotReload()` and `IContentHotReload`, development-time content hot reload.** The service watches every filesystem directory mounted as a content source (including one mounted later through `Mount` or `AddContentRoot`), calls `IContentRegistry.Reload` for each changed path on the frame thread once the path has been quiet for `ContentHotReloadOptions.SettleWindow` (default 200 ms), and raises `IContentHotReload.Changed` once per frame with the reloaded paths. A change to a path a later mount shadows is ignored, a deleted file is reloaded so the next read misses (as is every file under a deleted, renamed or moved folder), a root inside another root is mapped against each, a root whose folder is missing or goes (or, on Windows and macOS, is replaced by another folder) is watched again once it exists (checked once a second), a watcher that fails or overflows is logged and restarted, and a changed `archetypes/*.json` marks the archetypes stale for a lazy rescan. Without the call nothing is registered and no watcher or thread exists. A frame with nothing pending allocates nothing; a frame that reloads a batch allocates (accepted for a development tool). Starting a watcher lists its whole root once, on the frame thread, and keeps the paths (mods.md, *Cost*). **What to update:** nothing, unless you want it: call it behind your development flag, and rebuild what depends on the content from `Changed`. Do not register it in a shipping build.
- **New: `ITimeService.Step(int count = 1)` and `ITimeService.PendingSteps`.** Advances a paused game by
  exactly `count` fixed steps and one frame on the next frame, then it stays paused; the step frame's
  `DeltaTime` covers the steps and `FixedAlpha` is left where it was. Stepping a running game throws.
  **New: `ISceneLoader.RestartScene(sceneId)`, `ISceneLoader.TryGetSceneSource` and `SceneSource`.** The
  loader records the file and parameters of each scene's last load, and `RestartScene` replace-loads
  from them (the parameters keep the caller's comparer, and `RemoveScene` drops the record); a scene
  never loaded from a file, or one a budgeted commit is still filling, refuses with
  `InvalidOperationException`. **What to
  update:** nothing; all four interface members have default implementations, so a game's own
  `ITimeService` or `ISceneLoader` compiles unchanged (it refuses a step or a restart until it
  implements them).
- **New package: `Arcodiant.Empyrean.Dev`, development tools for a windowed game.** The run shell: `.UseDevRun(args)` on `EmpyreanHostBuilder` lets a command line load a named scene (`--scene`, `--scene-id`, `--param key=value`), run a set number of frames (`--frames`), write a screenshot (`--capture`) and exit with a code (`return host.RunDevRun();`). Scripted runs: `--input` replays recorded input, `--fail-on` fails on a logged error or warning, `--timeout` ends a run that hangs, `--capture-at` captures more frames and `--result` writes a JSON summary. The playback overlay: `AddEmpyreanUi()` + `AddDevPlaybackOverlay()` give play, pause, step and restart (F5-F8, `IDevPlayback`, `--paused`, `--pause-at`). And all of it as a code mod (`DevToolsCodeMod`, `AddDevTools(args)`) for a game that calls `UseCodeMods()`, started with `--dev`. It pulls in `…Hosting`, `…Graphics`, `…Ui` and `…Input`. Optional and dev-only; no engine package depends on it. See its guide for the arguments, the exit codes, a per-game dev host and the hook a game registers when a scene needs a mode or a player around it.

### Arcodiant.Empyrean.Dev

First release of the package: development tools for a windowed game. Optional and dev-only; it references `Arcodiant.Empyrean.Hosting`, `.Graphics`, `.Ui` and `.Input`, and no engine package depends on it.
- **The run shell.** `UseDevRun(args)` on `EmpyreanHostBuilder` reads `--scene=<content path>`, `--scene-id=<id>`, `--param key=value` (repeatable), `--frames=N`, `--capture[=path]` and `--frame-delta=S`: it loads the named scene after the game has initialised (creating the scene id if the game has not), runs N frames on a fixed clock, writes the last one as a PNG and stops the host. While the capture is written the run holds on its last frame with the game paused (`DevRunState.Capturing`). End `Main` on **`return host.RunDevRun();`** for the exit code: 0 for a clean run, 1 when the scene does not load or a capture is not written, 2 for an unhandled exception, 3 and 4 for the scripted-run failures below (`DevRunExitCodes`). A failure also sets the process exit code and writes its reason to standard error once. **`IDevRun`** exposes the run (`Arguments`, `Options`, `State`, `Frame`, `LoadedScene`, `ExitCode`, `Fail`, `Finish`); **`IDevRunParticipant`** is the hook a game registers to prepare a scene loaded outside its own flow (`RunStarting`, `SceneLoaded`) and a tool registers to act on frames (`FrameStarted`, `RunEnding`); **`DevRunArguments`** reads any `--name[=value]` (`Has`, `Value`, `Values`, `GetInt32`, `GetSingle`, `GetFlag`).
- **Scripted runs.** `--fail-on=error|warning` fails the run (exit code 3) when anything logs at or above that level; `--timeout=<seconds>`, counted from when the arguments are read, ends a run that has not reached its last frame (exit code 4), and a watchdog, armed when the host is built and disarmed when it is disposed, ends a host that stops making progress; `--input=<file>` replays a text script of frame-numbered key, mouse, cursor, scroll, text and gamepad events in place of the window's input; `--result=<path>` writes a JSON summary of the run (exit reason, frames, log counts and entries, captures, scene, parameters), also for a bad argument; `--capture-at=N,M` captures those frames too, and a run that ends early holds, paused, up to 5 s for those still being written. An input event or a `--pause-at` past the run's last frame is an argument error. Write a bare switch (`--paused`, `--capture`) as `=true` before a configuration switch, which the host's configuration would otherwise read as its value. A host that registers its own input source calls `UseDevRun` first to use `--input`.
- **Play, pause, step and restart.** **`IDevPlayback`** (`Play`, `Pause`, `TogglePause`, `Step(count)`, `TryRestart(out reason)`, `IsPaused`, `FixedSteps`, `PendingSteps`, `Restarts`, `ScenePath`, `CurrentScene`), with `--paused` and `--pause-at=N` (frames 1 to N − 1 run their fixed steps). **`AddDevPlaybackOverlay()`**, beside `AddEmpyreanUi()`, adds an on-screen panel with the scene, the frame and step counts and Play / Pause, Step and Restart, keyed F5 / F6 / F7 and shown or hidden with F8 (`IInputRebinder` actions, ids in **`DevPlaybackActions`**); it starts hidden in a run that ends by itself, `--overlay=shown|hidden` overrides that, and its controls act only while the run is `Running`.
- **The dev tools as a code mod.** **`DevToolsCodeMod`** is an `ICodeMod` that adds the dev run, content hot reload and the playback overlay to a game that calls `UseCodeMods()`, with the game's `Program.cs` unchanged. It reads the run's arguments from `Empyrean:Dev:Arguments` in configuration (**`ArgumentsKey`**) or from the process command line after **`--dev`** or `--dev=true` (**`CommandLineMarker`**, **`ReadArguments`**); with neither it adds nothing. **`AddDevTools(args)`** on `IServiceCollection` is the same set without a host builder.
- **Guides.** `AGENTS.md` (the arguments, exit codes and result file), `dev-host.md` (a per-game dev host: the game's registrations behind one entry point, the source-content mount and scene restart on edit, a participant for a scene the start flow does not show, a scene run as a test, the overlay) and `dev-tools-mod.md` (the mod project, its layout, the game-side conventions and the version rule).

## 0.133.0

### Arcodiant.Empyrean.Animation

- **Animated morph-target weights.** Set `Animator.MorphTargets` from `model.MorphTargets` (a scene's
  `"Skeleton": "<model>"` path now fills it from the same model) and a clip with a `MorphWeights` track writes the
  targets it animates into the entity's `MorphWeights` component, adding it seeded from the set's default weights
  when absent. Only targets a clip under the root can drive are written; every other entry (a game-written body
  slider) is left alone, and a target that stops being driven is written once at its default and then left to you.
  Cross-fades and `BlendPoseProvider` mix weights with the weight they mix bones with; a side that does not drive a
  target contributes its default. With `MorphTargets` null, or no track anywhere, nothing changes: no component is
  added and the bone pose is the same as before. A track whose target name the set lacks, or an unnamed track whose
  width differs from the set, throws the first frame the animator plays it.
- **`IMorphWeightSource`**, the optional companion a custom `IPoseProvider` implements to pose weights:
  `CollectDrivenTargets(MorphTargetSet, Span<bool>)` and `EvaluateWithWeights(Span<BonePose>, Span<float>, PoseScratch)`.
  `PoseScratch` gains `Reset(int, MorphTargetSet?)`, `MorphTargets`, `MorphTargetCount` and `FillDefaultWeights`, and
  `PoseLease.Weights`, a weight buffer rented with the pose buffer.
- **Pose layers compose morph weights.** A layer affects only the targets its own provider drives (a blink clip
  over a happy face leaves `Smile` alone), by its mode and `EffectiveWeight`: an Override layer lerps toward the
  layer's weight, an Additive layer adds its offset from the reference (the set's defaults for `FromBindPose`).
  One-shot fades scale the weights too. `MorphMask` (`None`, `All`, `Target`, `WithWeight`, indexer, `Weights`,
  `TargetCount`, `Targets`) and `PoseLayer.MorphMask` (also a `morphMask:` parameter on `Override`, `Additive` and
  both `AddOneShot` overloads) narrow or scale that per target and never widen it. A layer's targets join the
  animator's driven set, so adding or reaping a layer recollects it. A mask built from another set throws.
- **`ClipRetargeter` carries a clip's `MorphWeights` track through unchanged.** Names bind against
  the destination model's morph targets, not its bones.
- **Morph weights through blend trees, additive blends and `PoseGraph`.** `BlendTree1D`, `BlendTree2D`,
  `AdditivePoseProvider` and `PoseGraph` implement `IMorphWeightSource`: trees mix their children's weights with the
  same per-child weights they mix bones with, an additive blend adds `weight x (additive - reference)` over weights
  (unclamped, like bones; the animator clamps on write), and a graph state's weights cross-fade with the transition's
  eased weight, including an interrupted transition, which now freezes the weights and driven targets on screen along
  with the bones. A state with no weights track contributes the set's defaults. `AdditiveReference` carries a weight
  row: `FromBindPose` the set's defaults, `FromFirstFrame` the clip track's first row. Bone poses are unchanged.
- **Parameter-bound morph weights.** `MorphParameterBinding(Parameter, Target, Mode, Scale, Offset)` drives a morph
  target's weight from a float animation parameter with no clip: `value = parameter x Scale + Offset`, then
  `MorphBindingMode.Override` replaces the weight the graph and layers produced and `Additive` adds to it. Add
  bindings in code to `Animator.MorphBindings`, or author them in a `.posegraph.json` file as a root `"morphBindings"`
  array (`parameter`, `target`, optional `mode` `"override"`/`"additive"`, `scale`, `offset`); a graph carries them as
  `PoseGraph.MorphBindings` (also `PoseGraphDefinition.MorphBindings`, and a trailing constructor argument). They apply
  after the layers, the graph's first and then the animator's, in list order. A bound target is always in the driven set,
  and a removed binding leaves its target written once at its default. The loader checks the file's shape; a target
  name the animator's `MorphTargets` lacks throws on the first frame it is installed, naming the binding.
- **The animator clamps the morph weights it drives to [0, 1] on write.** An additive layer or an `Additive` binding that
  overshoots, or an `Override` binding that goes below 0, is written clamped; a target no clip, layer or binding
  drives stays as your code wrote it, unclamped. **What to update:** nothing, unless you relied on a driven target
  carrying a weight outside [0, 1] (write it yourself on an undriven target).
- **Clearing or replacing `Animator.MorphTargets` resets the targets it drove.** Setting it to null writes the old set's driven targets once at their defaults. Once the animator has updated
  with a set, assigning a different set, or any set after a clear, resets every entry of the entity's
  `MorphWeights.Weights` to the new set's defaults on the animator's next update, the ones you wrote included, so
  nothing carries across from the old set. Before the animator's first update with a set, an assigned set leaves the
  array as it is. The array is reset in place when the new set has the same number of targets, and is replaced when the
  count differs. Setting the set the animator already holds changes nothing. **What to
  update:** write your undriven targets again after the first update under the new set, and read
  `MorphWeights.Weights` again if the target count changed.
- **A scene's `"Skeleton": "<model>"` now opts the animator into morph weights.** An existing scene whose model has a
  glTF `weights` channel (imported before this release as no track) now has its clip drive those targets, and
  that clip's `Duration` grows to the weights channel's last key. **What to update:** if your code writes
  `MorphWeights` for targets those clips animate, the animator now owns them and overwrites your values each frame;
  opt out with `animator.MorphTargets = null`, or move that weight to a target no clip animates. The scene
  format has no field to opt out.
- **Binary break: trailing optional `morphMask` / `morphBindings` parameters.** `PoseLayer.Override`, `PoseLayer.Additive`,
  both `PoseLayer.AddOneShot` overloads and the `PoseGraphDefinition` constructor gained a trailing optional parameter
  and the old signatures are gone: callers are source-compatible, but an assembly built against the previous version
  throws `MissingMethodException`, so recompile it.
- **What to update for hand-built clips and custom composites.** A clip you rebuild by hand from an imported one (the
  way `AnimationEvents.Attach` does) must copy its `MorphWeights` track across, or the copy has none. A custom
  `IPoseProvider` that composes children and does not implement `IMorphWeightSource` makes its children's weights
  fall back to the set's defaults: implement the interface to pass them through.

### Arcodiant.Empyrean.Geometry

- **New: glTF `weights` animation channels import as `AnimationClip.MorphWeights`.**
  `MorphWeightTrack` (`Times`, key-major `Values` indexed `Values[key * TargetCount + column]`,
  `TargetCount`, `Interpolation`, `TargetNames`) is passive data; a clip with no morph animation has
  `MorphWeights` null. LINEAR and STEP import; CUBICSPLINE throws `NotSupportedException` as for bone
  channels, and an output count that is not `keys x targets` throws `InvalidDataException`. The track
  carries only the columns whose weight moves off the mesh's default at some key, named from the mesh's
  target names, so a flat column (a body-shape slider) is not driven by the clip. `Duration` now includes
  a weights channel's last key. Weights clips import on skinned models only, from the skinned mesh: an unskinned
  model, a node rig or a Parts load drops a `weights` channel, and if several nodes instance the mesh the first
  channel that yields a track wins. **What to update:** a clip's `Duration` can now be longer than before, since it
  includes the weights channel's last key: check any code that sizes a timeline or a loop from it.

## 0.132.0

### Arcodiant.Empyrean

- **Changed: the meaning of `EngineContent.MotionVectorIneligibleFragmentShader` and `MotionVectorNormalIneligibleFragmentShader`.** Skinned meshes now write real motion vectors, so the engine's own pipelines no longer use these two shaders (morphed, vertex-displaced and compute-backed meshes are still declined, by a per-instance flag read by `MotionVectorFragmentShader`). The ids and the shaders stay, for compatibility. **What to update:** nothing, unless a custom pipeline pairs `MotionVectorVertexShader` with one of them for skinned draws; that pipeline still runs, and its skinned meshes still read as declined.

### Arcodiant.Empyrean.Graphics

- **Added: temporal anti-aliasing, `GraphicsOptions.TemporalAntiAliasing` (default `false`).** On any `StandardHdr*` preset, raster or ray-traced, at every MSAA level, the scene is drawn with a per-frame sub-pixel jitter and a resolve blends frames into a history, after the MSAA resolve and before depth of field, bloom and the tonemap. `Standard` and `PixelView` ignore the option and log once. Camera projections, picking and `ScreenPointToRay` stay unjittered; Mode2D cameras, the overlay and UI are never jittered, and Mode2D content that writes depth (opaque or cut-out) on a different depth layer from the Mode3D camera it overlaps passes through the resolve unchanged (on the same depth layer it is resolved with the 3D scene); alpha-blended content on a Mode2D camera layered over 3D writes no depth, is resolved with the 3D scene and can smear when the 3D camera turns, so draw HUDs with the engine's UI or overlay. The resolve owns each pixel by the Mode3D camera that drew it, tracks up to 8 Mode3D cameras per view (a ninth outputs the current frame every frame and logs a warning once), takes each pixel's motion and reprojection from its own camera, and keeps history and neighbourhood apart between cameras with different viewports, so a picture-in-picture or a neighbouring split-screen viewport adds nothing to another camera's history; cameras sharing a viewport (the view layer over the world, depth layers of one view) share them, so the silhouette between them is anti-aliased like any other edge. Toggle it at runtime by changing the option and calling `IRenderPipelineSystem.Rebuild()`. With the option off nothing changes, apart from the skinned-motion item below. See `guides/temporal-anti-aliasing.md` and `recipes/temporal-anti-aliasing.md`. **What to update:** nothing, unless you want it: set the option. Measured on an RTX 5070 Ti at 1920x1080: the resolve costs about 0.19 ms and the extra depth prepass about 0.02 ms on the reference scene (400 cubes and one skinned character; not a worst case), plus a motion target and two `Rgba16Float` history targets per view.
- **Added: `IRenderPipelineSystem.TemporalAntiAliasing`, `RenderPipelineContext.TemporalAntiAliasing`.** The first reads back whether the composed pipeline runs a temporal resolve (the option on and a preset that composes it), as `SampleCount` does for MSAA; it is a default interface member returning `false`, so existing implementations compile unchanged. The second is a trailing `bool = false` parameter on the `RenderPipelineContext` record struct carrying the requested value into a `UseRenderPipeline` callback. Constructing a context keeps compiling, but the record's `Deconstruct` gains an element, so a positional deconstruction of a `RenderPipelineContext` stops compiling, and an assembly compiled against an earlier release must be recompiled (the constructor signature changed). **What to update:** recompile; add one more element to any positional deconstruction of a `RenderPipelineContext`; nothing otherwise.
- **Added: `TemporalFrame` and `RenderStageContext.Temporal`, for a screen-space stage.** `TemporalFrame(bool ResolveFollows, long FrameIndex, Vector2 Jitter)` says whether a resolve follows the stage this frame, the frame number, and the jitter in target pixels (`+y` down the image, `[-0.5, 0.5)`, zero when no resolve follows). `JitterProjection(Matrix4x4, Extent2D)` applies the same jitter to a projection and returns it unchanged at zero jitter; `JitterPhases` is 16. `ResolveFollows` is `true` for `AfterOpaque` and `Effects` stages and the engine stages before the resolve, and `false` after it and with TAA off. `RenderStageContext` gained a trailing `temporal` constructor parameter (`default` outside a pipeline); existing constructor calls keep compiling, but the constructor signature changed, so an assembly compiled against an earlier release must be recompiled. **What to update:** recompile anything that constructs a `RenderStageContext` (a test harness, typically); a stage that samples stochastically can vary its pattern per frame only when `ResolveFollows` is true; a stage that rasterises into the scene targets applies `JitterProjection`; a stage reconstructing positions from jittered depth subtracts `Jitter`. Nothing otherwise.
- **Added: `StandardHdrTargets.Motion` and `StandardHdrTargets.JitteredHdr`.** Two trailing optional members handed to `AfterBloom` and `FinalStage` callbacks when TAA is on: the motion target (`Rgba16Float`, current minus previous viewport UV in `rg`, `b` = 1 where tracked) and the single-sampled colour before the resolve. Both are `null` with TAA off, in `Effects` and `AfterOpaque` callbacks, and on a pipeline with no resolve. `StandardHdrTargets` is a record struct, so its `Deconstruct` gains two elements: a positional deconstruction stops compiling, and an assembly compiled against an earlier release must be recompiled. **What to update:** recompile; add two elements to any positional deconstruction of a `StandardHdrTargets`; nothing otherwise.
- **Changed: skinned meshes now write motion vectors, which changes the denoised traced presets with TAA off.** The previous frame's bone palette is kept per `SkinnedPose` (no public change), so skinned meshes no longer ghost under TAA, and the traced denoisers (shadows, reflections, global illumination) now reproject skinned content's history. With TAA **off**, skinned characters' denoised lighting on those presets changes slightly (less noise on the figure) where it was unchanged before. Morph-targeted, vertex-offset-displaced and compute-backed meshes still write no motion. **What to update:** re-pin any golden image of skinned content on a denoised traced preset.
- **Added: TAA on XR eye views.** The option applies to eye views on the `StandardHdr*` presets: jitter per eye at the eye's extent (one phase for both eyes), history and the camera-cut test per eye, the runtime and the mirror getting the resolved image. Poses submitted to the runtime stay unjittered. **What to update:** nothing; XR renders as before until the option is set.
- **Known limits.** A 1-2 pixel ring beside a moving silhouette can keep a little of the object's colour for a frame; meshes with no motion (above) soften or trail briefly in fast motion; at MSAA 8x, TAA is not sharper on still edges than MSAA 8x alone; the camera-cut threshold (5 m or 45 degrees in one frame) has no public setting. Softness, ghosting and cost in a headset were not judged.

### Arcodiant.Empyrean.Xr

- **Changed: `GraphicsOptions.TemporalAntiAliasing` applies to the eye views.** With the option on, the `StandardHdr*` presets jitter each eye at the eye's own extent (one phase for both eyes), keep the temporal history and the camera-cut test per eye (two history images per eye, at eye resolution), and hand the runtime and the desktop mirror the resolved image. The poses you submit stay unjittered. The option is off by default, so an existing game renders as before. **What to update:** nothing, unless you set the option; softness, ghosting and the cost at real eye sizes were not judged in a headset.

## 0.131.7

### Arcodiant.Empyrean.Geometry

- **Added: `VertexSemantic.ShaderParameters`**, a per-instance `Float4` at vertex-input location 25: the game-defined per-instance shader parameters the graphics package writes for a fragment variant. **What to update:** nothing; a `switch` over `VertexSemantic` that throws on an unknown member needs the new case only if it sees the graphics package's instance layout.

### Arcodiant.Empyrean.Graphics

- **Added: per-instance shader parameters (`MeshInstance.ShaderParameters`, `InstanceStore.SetShaderParameters` / `GetShaderParameters`).** Four game-defined floats per instance (`Vector4`, default zero) that a fragment variant reads beside `instanceColor`, by declaring the entry-point input `[[vk::location(15)]] nointerpolation float4 shaderParameters : TEXCOORD15` after `StandardFragmentInput` (and after `CutawayFragmentInput` when it takes that). The engine never interprets them. A write is 16 bytes in the per-instance stream, settable every frame like `Tint`, and builds no pipeline and no `Material`. One value per instance for every submesh, in `Mode3D` and in both `Mode2D` sub-passes; raster colour pass only (depth, shadows and rays don't see it), and the engine's own fragment stage ignores it. A scene file sets it as `"ShaderParameters": { "X", "Y", "Z", "W" }` on a `MeshInstance`, and as an object or `[x, y, z, w]` (a missing axis 0) on an `InstancedBatch` instance entry. See the materials-and-instances guide. **What to update:** nothing; to use it, set the value and add the location-15 input to your variant. A variant that does not declare it draws as before.
- **Changed: `StandardInstanceData` is 176 bytes** (was 160). `ShaderParameters` (a `Vector4`) is at offset 152 and the cutaway payload moved to the end, `Clip` at 168 and `Fade` at 172; `StandardInstanceData.Layout` declares the new field as `VertexSemantic.ShaderParameters` at location 25. **What to update:** a pipeline of your own that binds `StandardInstanceData` through `StandardShader.InstanceLayout` needs no change (the stride follows, and an attribute your vertex shader does not read is left out). Code that hard-codes the old 160-byte stride or the `Clip` / `Fade` offsets moves to the new values.

## 0.131.6

### Arcodiant.Empyrean.Graphics

- **Added: shorter `RenderLayerMask` forms in scene and archetype files.** Every `RenderLayerMask` field (`Camera`, `MeshInstance`, `InstancedBatch`, `TileMapLayer`, the lights, `EnvironmentLight`, `ProceduralSky`, `DistanceFog`, and your own components) now reads a number (`"RenderLayerMask": 6`), a list of bit indices from 0 to 31 (`[1, 2]`, the same mask; `[]` is none), or `"None"` / `"Default"` / `"All"` (any case), as well as `{ "Value": 6 }`. A negative or fractional number, an index outside 0-31, an unknown name or an object without a numeric `Value` fails the load naming the field. `System.Text.Json` now writes a mask as its number rather than `{ "Value": N }`. **What to update:** nothing; `{ "Value": N }` still reads, except an empty `{}`, which used to read as no layers and now fails (write `"None"` or `[]`), and an object with any key besides `Value`, whose extra keys used to be ignored and now fail the load (drop them).
- **Added: an inline translucent material in scene files.** `"Material": { "Color": "#RRGGBBAA", "Blended": true }` draws the solid colour in the blended pass, so its alpha blends against what is behind it (as `Material.BlendedSolidColor` does in code); add `"Lit": true` to light it too. Without `Blended` the object form stays opaque, as before. **What to update:** a translucent solid colour that needed a material file can move inline.

## 0.131.4

### Arcodiant.Empyrean

- **New: `engine.frame_wait_ms` and `engine.frame_work_ms` (`EngineMetrics.FrameWaitMs`,
  `EngineMetrics.FrameWorkMs`).** Two Timers recorded beside `engine.frame_wall_ms` for the same
  turn: wait is the time the frame thread spent blocked (the frame slot's fence, the swapchain acquire
  and present, the device idle before a swapchain rebuild, the offscreen renderer's wait for its frame,
  the frame pacer's sleep and an XR runtime's frame wait), and work is `wall - wait`. Under vsync the wall reads the refresh interval; work does
  not. Both are on the debug HUD after "Frame wall". metrics.md lists what counts as wait and which
  turn an `engine.gpu_ms` sample pairs with. **New: `IFrameWaitRecorder`**, registered by
  `AddEmpyreanCore`, for a custom frame clock or other frame-thread code to report a blocking call of
  its own as wait; inject it rather than registering your own. **What to update:** a test or capture harness that gates a CPU hitch on
  `frame_wall_ms` with vsync off can gate on `frame_work_ms` with vsync on, and bound `engine.gpu_ms`
  for a GPU-bound hitch, which reads as wait. A debug HUD with a fixed line budget shows two more lines.

## 0.131.3

### Arcodiant.Empyrean.Graphics

- **Added: named `shaderParams` in material files.** `shaderParams` may now be an object keyed by parameter name, `{ "bandCount": 4, "rampTexture": { "texture": "textures/ramp.png" } }`, as well as the positional array. The names come from a manifest next to the shader, named by replacing its `.spv` extension with `.params.json` (`shaders/toon.frag.spv` → `shaders/toon.frag.params.json`), holding `{ "params": ["bandCount", "rampTexture"] }` with position N naming word N. Values take the same number and texture-entry forms as array entries, and the two forms produce the same variant bytes. A key the manifest does not declare or a key set twice fails the load naming the shader and the key; a shader with no manifest fails naming the shader and where the manifest was looked for; a malformed manifest fails naming its path. **What to update:** nothing; array-form material files load as before and never read a manifest. An object `shaderParams` used to fail with "must be an array" and now fails asking for the shader's manifest.

## 0.131.2

### Arcodiant.Empyrean

- **New: `SceneLinkScope` on `ISceneManager.LinkScene(sceneId, rootId, scope)`.** The two-argument
  `LinkScene(sceneId, rootId)` stays and means `Full`, which is today's link: drawn, lit and collided with the root as one world space.
  `Rendering` draws and lights the scene with the root's cameras and lights but keeps its own world
  space (`GetWorldSpaceKey` returns the scene), so its bodies stay in their own collision world and
  frame. Use it to see a hull's interior, anchored to the hull and running its own physics, from the
  hull's scene with one camera. `GetSceneLinkScope(sceneId)` reads the scope back (`null` when
  unlinked), and linking again with another scope changes it and bumps `SceneGroupVersion`.
  **Consumer action:** an interior drawn by a second camera layered over the exterior one (same
  viewport, its pose kept on the exterior camera's) can drop that camera and its copies of the
  exterior's lights, and link with `SceneLinkScope.Rendering` instead. A custom `ISceneManager` must
  implement the three-argument `LinkScene` (the two-argument one has a default that forwards `Full`),
  and should implement `GetSceneLinkScope` (the default reports every link as `Full`). Large-world:
  listing a rendering-linked scene in `Empyrean:LargeWorld:Scenes` warns, as listing any linked scene
  does, and so does an unanchored rendering-linked scene under a listed root: anchor it to an entity
  of the root, preferably while loading (the check reruns when a linked scene's anchor changes).
  `SceneGroupVersion` now also changes when a linked scene gains or loses its anchor.

### Arcodiant.Empyrean.Physics

- **Changed: a scene linked with `SceneLinkScope.Rendering` keeps its own collision world.** Only a
  `Full` link (the default) puts a linked scene's bodies in its root's world; a rendering-only link
  leaves them in the scene's own world, in its own frame, and `ICollisionWorlds.For` returns that
  world. **Consumer action:** none for existing links.

## 0.131.0

### Arcodiant.Empyrean.Graphics

- **Added: subsurface inputs on PBR materials (`MaterialFlags.Subsurface`, `SubsurfaceScattering`).** A `Pbr` material can carry a scatter colour (`Vector3`, default (1, 1, 1), tinting the mean free path per channel), a mean free path in metres, a world-unit thickness factor (default 0, no transmission) and an optional thickness map read from G and loaded linear (a map texel of 0 is zero thickness; only a factor of 0 means no transmission). Set them with `Material.Pbr(..., subsurface: new SubsurfaceScattering { MeanFreePath = 0.004f, ... })` or `material.WithSubsurface(inputs)`, which keeps every other field (a loaded model's own maps included); read them back through `Material.ScatterColor`, `MeanFreePath`, `Thickness` and `ThicknessTexture`. The constructor takes a `subsurface` argument too, but stores flags as supplied, so inputs given without `MaterialFlags.Subsurface` have no effect and are warned about once. A negative or non-finite input throws `ArgumentOutOfRangeException` naming the property, and `Subsurface` without `Pbr` is warned about once, like a lighting modifier without `Lit`. In a material file, a `"subsurface": { "scatterColor", "meanFreePath", "thickness", "thicknessTexture" }` object sets the flag (its keys are case-sensitive, like the rest of the file) (`meanFreePath` required; `thicknessTexture` takes a path or a texture entry with sampler keys); the object without `"pbr"` in `flags`, `"subsurface"` in `flags` without the object, a negative value or an unknown key fails naming the key. **Shading.** A subsurface material now shades with them: every directional, point and spot light uses a pre-integrated diffuse that depends on the surface's curvature (a wide, soft, reddened terminator where Lambert is hard and black), and where `Thickness` is above 0 a light behind a thin part shows through it, tinted by the scatter colour and falling off with the thickness. Curvature is the surface's larger principal curvature, from the vertex normals, so cylinders (arms, fingers) shade the same at any angle on screen and match their traced reflections; a mesh without normals or a flat surface shades as Lambert. On the raster path the thickness map is sampled through its mips, so a mipmapped map does not alias at a distance; traced hits read its top level. The table the diffuse is read from is built when a subsurface material is loaded or pre-resolved (about 0.1 s, once), or at its first draw if it was neither. A thickness map texel of 0 is zero thickness and transmits fully; only a `Thickness` factor of 0 turns transmission off, and a scatter channel of 0 never transmits. The raster path tests the transmitted light's shadow at the far side of the part for the shadow-casting spot and point lights and the first directional light; later directional lights, a traced-shadow preset and traced hits transmit unshadowed. A lit subsurface surface reads its shadow from a point moved out along the normal by `MeanFreePath * max(ScatterColor)`, so an occluder closer than that distance (a few millimetres at skin scale) does not shadow it. Specular, indirect light and emission are unchanged, and a traced reflection, traced GI and the DDGI probe update shade the material the same way (see the traced-hits entry below). See the subsurface guide. **What to update:** nothing; a material without the flag renders, and packs into the material table, exactly as before.
- **Added: subsurface fields in the material table and the Slang module.** `MaterialTableEntry` gains `ThicknessSlot`, `Thickness` and `MeanFreePath` at bytes 20-31 and `MaterialScalars` gains `ScatterColor` at bytes 52-63, both former padding, so the entry stays 128 bytes. The module's `MaterialScalars` gains `scatterColor`, `meanFreePath`, `thickness` and `thicknessSlot`, and `SubsurfaceFlag` (`0x400`) is the flag's bit. All four are zero without the flag. **What to update:** nothing, unless your own shader declared the 20-31 or 116-127 gap of the table as padding of its own; read the table through `materialScalars` instead.
- **Added: subsurface diffuse at traced hits (`HitGeometry.curvature`, a `shadeRayHit` overload taking `curvature`).** A subsurface material seen in a traced reflection, by traced GI or by the DDGI probe update now shades its direct lights with the same pre-integrated diffuse as the rasterised surface. `HitGeometry` gains `float curvature` (1 / Rc from the hit triangle's vertex normals, 0 without normals), which `hitGeometryToWorld` divides by the instance's scale. **What to update:** a ray stage of your own that shades hits passes `world.curvature` as the new last argument of `shadeRayHit`; the forms without it shade a subsurface material with Lambert diffuse, as before. Recompile shaders that build a `HitGeometry`. Frames with no subsurface material are unchanged.

## 0.130.0

### Arcodiant.Empyrean.Animation

- **`IIkTargetSystem`, to set IK targets before the animator.** A system that sets a limb target, look target or
  solver weight in its `Update` implements the new empty marker interface `IIkTargetSystem`, and the animator orders
  itself after every implementer, so a world target set there is met where drawn in the same frame. A system
  `Update` with no ordering edge runs after the animator and its world target is met a frame late. Entity targets
  are read as drawn: one placed by a `BoneAttachment`, or a model part, is a frame behind; target a bone for a prop
  on the same character. The inverse kinematics guide's *Limb targets and frame order* has the full table.
- **Twist bones on two-bone limbs.** `IkLimbDefinition` has `UpperTwist` and `LowerTwist`, lists of
  `IkTwistBone(Bone, Fraction)` (default empty), and a `*.ikrig.json` limb takes `"UpperTwist"` / `"LowerTwist"` arrays
  of `{ "Bone", "Fraction" }`. Only the twist the limb's IK adds is shared out, so a clip's own twist is kept: a lower
  twist bone (below the mid bone) shows `Fraction` of the end bone's IK twist about the forearm, an upper one (below
  the root) `Fraction` of the roll IK leaves at the elbow (the mid bone's twist about the upper arm, relative to the
  root), so the upper arm carries that roll from 0 at the shoulder to the full roll at the elbow. `Fraction` is clamped to [0, 1] and NaN reads as 0;
  a twist bone outside its segment, one that is the limb's mid, end or pole bone, an upper twist bone below the mid
  bone, or a lower twist bone below the end bone is a load error for a rig validated at load (content and scene paths); a rig assigned in code logs the bone and leaves it out. A limb with no twist bones, or at weight 0, is unchanged.
- **Limb IK targets in world space and on an entity.** `IkLimb.Target` is now an `IkLimbTarget?`, a struct with a
  `Kind` (`Bone`, `World`, `Entity`) built by `IkLimbTarget.Bone(bone, offset[, rotation])`,
  `IkLimbTarget.World(point[, rotation])` or `IkLimbTarget.Entity(entity, offset[, rotation])`. A world point (and
  rotation) is in world space and converts through the animated entity's `WorldTransform`; a world target given no
  rotation is positional only, and the hand keeps its animated rotation. An entity target is a frame in that entity's
  space, read from its `WorldTransform` as drawn this frame (one placed by a `BoneAttachment`, or a model part of an
  animated entity, is read a frame behind: for a prop on the same character keep `BoneRelativeTarget`); a destroyed
  entity, or one with no `WorldTransform`, skips the limb for that frame, as does a point or rotation that is not
  finite. `default(IkLimbTarget)` is no target, the same as null. Weight 0 or a null target is unchanged:
  bit-identical to no IK. **What to update:** `limb.Target = BoneRelativeTarget.FromAttachment(...)` still compiles
  (an implicit conversion); code that reads the target changes from `Target.Value.Bone` / `.Offset` / `.Rotation` to
  `Target.Value.BoneIndex` / `.Position` / `.Rotation`, after checking `Target.Value.Kind == IkLimbTargetKind.Bone`.
- **A per-limb IK result.** `IkLimb.Result` is an `IkLimbResult(IkLimbReach Reach, float Shortfall)`, rewritten every frame the IK stage runs. `Reach` is `Reached`, `TooFar` (the target is beyond full extension) or `TooNear` (inside the minimum reach), or `Inactive` when the limb was skipped (weight 0, unresolved bones, no target, a target that did not resolve) and after a rebind. `Shortfall` is the gap in world metres, so an entity scale counts, and is 0 unless the reach is `TooFar` or `TooNear`. It is measured on the full-weight solve, so a limb still fading in already says whether its target is reachable; a gap within 1e-4 of the limb length reads as `Reached`, as does a limb whose root and mid cannot turn because a bone is degenerate (its end bone still takes the target's rotation). Reading it allocates nothing. **What to update:** nothing breaks; read it to step closer or lower the weight instead of guessing from bone positions.

## 0.129.6

### Arcodiant.Empyrean.Graphics

- **Fixed: a high-polling-rate mouse no longer stalls the frame loop on Windows.** With a 1000 Hz mouse moving over the window, the once-per-frame event poll ran for as long as the mouse moved (frames of 40 ms to several hundred ms). The poll now handles at most one mouse move and returns; the next frame's poll delivers the latest position. The fix is in the GLFW that `Arcodiant.Vulkan` 0.3.2 ships. While the cursor is locked for mouse look (`CursorMode.Locked`, GLFW's `Disabled`) and the window has focus, the poll behaves as before, so the stall can still happen in that mode. **What to update:** a package source your NuGet feeds list must provide `Arcodiant.Vulkan` 0.3.2, or restore fails; a project that references `Arcodiant.Vulkan` directly at 0.3.1 moves to 0.3.2. If you registered your own GLFW cursor-position callback, it now fires at most once per frame in `Normal` and `Hidden` cursor modes, and a click or key queued behind a mouse move is delivered one frame later.

### Arcodiant.Empyrean.Input.Glfw

- **Fixed: a high-polling-rate mouse no longer stalls the frame loop on Windows.** Moving a 1000 Hz mouse over the window kept the per-frame event poll running for as long as the mouse moved, dropping the frame rate to as low as single digits; it now delivers at most one cursor move per frame (the latest position) and returns. The fix is in the GLFW that `Arcodiant.Vulkan` 0.3.2 ships, which this package now depends on. It applies in `CursorMode.Normal` and `Hidden`; in `CursorMode.Locked` (mouse look) the poll behaves as before while the window has focus, so the stall can still happen there. **What to update:** nothing. A game that counted cursor-move events per frame now sees at most one; positions and deltas are unchanged. A key or click that arrives in the same instant as a mouse move can land one frame later.

## 0.129.5

### Arcodiant.Empyrean.Graphics

- **Fixed: samples and games no longer log `Shader-OutputNotConsumed` with validation on.** The engine's
  colour, depth-prepass, billboard and full-screen pipelines each wrote a varying, or fetched a vertex
  attribute, that the next stage did not read. Every scene printed the warning, and the layer's repeat
  limit then hid any other warning with the same id. Images are unchanged.
- **Changed: `IPipelineManager.CreateGraphicsPipeline` leaves out vertex attributes your vertex shader does
  not read.** An attribute in your `VertexLayout` or `InstanceLayout` whose location the vertex module
  declares no input for is no longer part of the pipeline's vertex input. Strides are unchanged, so the
  buffers you bind need no change. **What to update:** nothing; if you split a layout only to silence
  this warning, you can share one again.
- **Changed: `CompositeStage` pairs a fragment shader that reads no UV with a full-screen vertex shader that
  writes none.** A composite whose fragment shader declares no input at location 0 (it reads
  `gl_FragCoord` only) no longer triggers an unconsumed-output warning. Shaders that read the UV at
  location 0 are paired exactly as before.

## 0.129.3

### Arcodiant.Empyrean.Graphics

- **`IRayTracedVisibilitySource.ActiveVisibilityBuffer` is not stable between frames; bind it every frame.**
  Its documentation said it changed only on a resize. `VisibilityDenoiseStage` alternates between two
  buffers, one per frame, so a stage of yours that bound it once, or only on a resize, read the previous
  frame's buffer every other frame. Write it into a fresh transient set each frame.
- **Guide: traced shadows on geometry your own stage draws.** `guides/ray-traced-shadows-and-ao.md` now
  covers it: the stage's own depth prepass into the trace depth, reading `ActiveVisibilityBuffer` (a
  one-layer `sampler2DArray`, `r` = the sun's visibility, `g` = AO), and a hand-composed pipeline.

## 0.129.0

### Arcodiant.Empyrean

- **New: `ISceneMoveListener`.** `ISceneManager.MoveEntity` calls `OnEntityMoved(entity, fromSceneId,
  toSceneId, keepWorldPose, in fromToWorld, in toToWorld)` on every registered service, system or
  direct `ISceneMoveListener` registration, once per move, after the entity's scene tag and pose
  changed, with both scenes' frames from before the move. **Consumer action:** none unless you keep
  per-scene state for an entity; implement it to follow moves instead of polling scene tags.
- **New: `RenderInterpolation`**, a component for a root entity moved on the fixed step: it draws
  between its last two fixed-step poses at `time.FixedAlpha`, and its descendants and every scene
  anchored to it follow, so a fast hull and its interior stop juddering on a high-refresh display.
  `GetComposedSceneToWorld` returns the interpolated frame; `Transform3D`, `GetSceneToWorld` and
  physics keep the live pose. `MoveEntity` restarts the history of each marked entity it moves. Loadable from scene JSON. Nothing changes for entities without it. To
  adopt: add it to the moving root and make a following camera a child of it (or of its interior).
- **New: `IWorldTransformService.GetComposedSceneToWorld(sceneId)`**, the scene-to-world frame the transform pass used this frame (identity for an unanchored scene), for converting world-space queries the way the scene was drawn. A custom `IWorldTransformService` must implement it.
- **New: `ISceneFrameMotion`**, registered by `AddEmpyreanCore()`: how each active anchored scene's
  frame moves, measured from the anchor's pose at the end of every fixed step. `GetMotion(sceneId)`
  returns a `SceneFrameMotion` (`LinearVelocity`, `AngularVelocity`, `LinearAcceleration`, `None`);
  `GetPointVelocity(sceneId, scenePoint)` the world velocity of a point fixed in the frame;
  `ResetMotion(sceneId)` forgets the history after you teleport an anchor. Unanchored scenes cost
  nothing and report `None`. **Consumer action:** if your game derives a ship's velocity itself to
  carry a character's velocity across `MoveEntity`, you can read it here instead (*Scene frames* in
  AGENTS.md).
- **New: `IWorldTransformService.EnsureComposedInScene(Entity)`**, an entity's matrix in its scene's
  own frame: the transform chain composed up to the scene root without the scene's anchor. For an
  anchored scene it is the scene-local pose (and the entity's `WorldTransform` is brought up to date, as by `EnsureComposed`); for anything else it is `EnsureComposed`, bit for bit. A
  custom `IWorldTransformService` must implement it.
- Physics bodies in an anchored scene are now supported (see the Physics changelog); the gotcha
  saying otherwise is gone.

### Arcodiant.Empyrean.Physics

- **New: opt-in fictitious force in an accelerating scene.** `ICollisionWorlds.SetFictitiousForceScale(sceneId, scale)` /
  `GetFictitiousForceScale` (default 0, off; per world like `SetSolverSteps`; negative or non-finite throws). With a
  non-zero scale, before each step every dynamic body of an anchored scene's world gets the velocity change
  `-scale * a * dt`, `a` being the anchor's linear acceleration from `ISceneFrameMotion` taken into the scene, so a
  hard manoeuvre shoves loose props (1 = a full push, 0.5 half). Sleeping bodies wake when the acceleration changes by
  more than `PhysicsOptions.FictitiousWakeThreshold` (default 0.05 m/s^2; validated at startup: finite, not negative). Characters, kinematic and static bodies are
  untouched. **What to update:** nothing unless you want it; unanchored scenes and scale 0 behave as before.
  `ICollisionWorldBackend` gained a defaulted `IsAwake(BodyHandle)`.
- **`MoveEntity` carries physics between scene frames.** A body or character whose entity moves to a
  scene of another collision world leaves the old world and is created in the new one inside the
  `MoveEntity` call, so a fixed step before the next mirror neither loses it nor steps it in the old
  frame. With `keepWorldPose: true` its velocities are re-expressed so the world velocity is kept: a
  dynamic body's live linear and angular velocity (also written to `RigidBody.LinearVelocity` /
  `AngularVelocity`) and `CharacterMotion.Velocity` gain the source frame's motion (from
  `ISceneFrameMotion`) and lose the destination's. With `keepWorldPose: false` the numbers carry over
  unchanged. A move between scenes of one group keeps the live body as before. **What to update:**
  drop any velocity hand-off you wrote around `MoveEntity` for `RigidBody` or `CharacterMotion`
  entities; a character driven by `ICharacterControllers.Move` directly still re-expresses its own
  velocity (core guide, *Scene frames*).
- **New: world-space queries into a scene's world.** `ICollisionWorlds.RaycastWorld`, `RaycastAllWorld`, `SweepSphereWorld` and `OverlapSphereWorld` take a `QueryFrame` (`Simulation` or `Rendered`) and world-space inputs, convert through the scene frame, and return `WorldRaycastHit` (the scene-local `RaycastHit` plus world point, normal and distance). Box and capsule have no world form. A custom `ICollisionWorlds` must implement them.
- **Physics in anchored scenes.** A collision world now simulates in its key scene's frame. An
  anchored scene's bodies, kinematic colliders and characters are built from their scene-local pose
  and written back to `Transform3D` as scene-local poses, so the anchor's motion carries them and
  shoves nothing. Previously they were built in world space and the write-back applied the anchor
  twice. **What to update:** velocities, forces, ground state, contacts and `ICollisionWorld` queries
  for an anchored scene are in that scene's local frame; convert world-space inputs with
  `ISceneManager.GetWorldToScene`. Unanchored scenes are unchanged, bit for bit, in a scene's own
  simulation; a cross-world `MoveEntity` now hands the body off at the call (contact exits fire then, and
  the destination body is created at once, seeded from the live velocities).
- A linked scene anchored differently from its root is simulated in the root's frame through the
  relative frame between them and logs `LinkedSceneFrameDiffers` (event 9014, Information) once.
- **`GroundState.AngularVelocity`.** The ground body's angular velocity (radians/second), zero when airborne
  or on static ground. **What to update:** a character riding a turning platform can turn with it by adding
  `AngularVelocity.Y * deltaTime` to its facing. `GroundState.Velocity` is documented as the ground's velocity
  at the contact point with the rotation included, which the backend already reported.

## 0.128.0

### Arcodiant.Empyrean.Input

- **Added: capture-to-bind for joystick controls and role assignment by capture.** `CaptureFilter` gains `AcceptJoystickButtons`, `AcceptJoystickHats`, `AcceptJoystickAxes`, `JoystickRole` (required with any of them), `JoystickMinTravel` (default 0.5 of raw travel, a quarter of the [-1, 1] span; a value outside `(0, 2]` throws `ArgumentOutOfRangeException`) and `JoystickPerModel`. An axis captures on travel from the value it had when the capture started (so a parked lever can be captured); buttons and hats capture on the press edge. An unassigned role takes the capturing device. A role held by another device, or saved to a device that is not connected, is left unchanged and the result carries the new `CapturedBinding.RoleConflict` (`JoystickRoleConflict(Role, HeldBy, HeldByIdentity, CapturedFrom)`) with `Action` and `Axis` both null; `HeldBy` is the connected holder or null when the saved device is absent, and `HeldByIdentity` is the saved identity either way. A capture lands in the per-model set (the binding takes the device GUID as its `Model`) when the action or axis already has a binding for that role and model, and is model-less otherwise; `JoystickPerModel` forces the model set. The new `IInputRebinder.CaptureNext(ActionId, CaptureFilter, CancellationToken)` names the action being rebound so this rule can see its bindings (the default implementation calls the filter-only overload, which cannot). Rebinding an axis keeps the current joystick binding's `AxisShape` and `AxisRange`, so a `Unit` throttle stays `Unit`. `IJoystickRoles.CaptureRole(role, minTravel, ct)` assigns a role to the device the player moves (`minTravel` validated the same way). **What to update:** a capture result handler should check `RoleConflict` when it accepts joystick controls and handle a null `HeldBy` (ask whether to replace the absent device); call `CaptureNext(ActionId, ...)` rather than the filter-only overload when rebinding an action, so a capture follows the per-model rule; a custom `IInputRebinder` may override the new overload; a custom `IJoystickRoles` implementation must add `CaptureRole`.
- **Added: joystick bindings.** `JoystickAxisBinding` (with `AxisRange.Bipolar` / `Unit`; `Unit` remaps the raw value to `[0, 1]` before shaping, and `Invert` reads `1 - v`), `JoystickButtonBinding` and `JoystickHatBinding` (held while the hat mask contains every bit of the direction) read the device a role resolves to through `IInputBindingService`, combine with key and pad bindings under `AxisAggregation`, and take an optional `model` (a device GUID) for a per-model set. Bindings-file types `joystickAxis`, `joystickButton`, `joystickHat` (fields `role`, `axis` / `button` / `hat`, `direction`, `range`, `shape`, `model`); once any loaded bindings file has a `"joystickRoles"` list, a joystick binding of any loaded file must name a role on the merged roster (every file's list plus every role declared in code through `IJoystickRoles.DeclareRole` before the file loads), whatever order the files load in, else the file whose load leaves one undeclared is refused; with no list in any file and no role declared in code, roles are not checked; a hat `direction` naming opposites (`Up|Down`, `Left|Right`) is refused; an override file whose `joystickRoles` is a list rather than the role map is refused with a message naming the expected shape. `BindingDeviceKinds` maps them to `DeviceKind.Joystick`, the rebinder treats the same role and control as a conflict when the models are equal or either binding has no model, and `BindingDisplayFormatter` prints "Stick B7" / "Stick hat Up" / "Stick hat Up+Right" (new protected virtual `RoleLabel`). A `Unit` axis whose index the device does not report reads 0. **What to update:** nothing; a custom `IBindingDisplayFormatter` need not change.
- **Added: joystick last-used tracking.** `IPlayerInputTracking` now reports `DeviceKind.Joystick` (and the joystick as `LastUsedDevice`) when a joystick axis moves more than the new `DeviceTrackingSettings.JoystickAxisActivityDelta` (default 0.15, `Empyrean:DeviceTrackingSettings`; validated in `(0, 2)`) from a baseline taken at connect and reset after each activity, or when a button is pressed or a hat moves to a direction. A lever parked at an end stop is not use. Pads are unchanged. **What to update:** nothing; a prompt resolver that keys on the kind sees `Joystick` where it saw `Unknown` or the previous kind.
- **Added: joystick roles.** `IJoystickRoles` (registered by `AddEmpyreanInput`) maps game-declared role names to joysticks, many to one: `DeclaredRoles` / `DeclareRole`, `Assign` (by `DeviceId` or `JoystickIdentity`), `Clear`, `TryGetAssignment`, `TryGetDevice`, `TryGetIdentity` and the `RoleDeviceChanged` event (`JoystickRoleChange`). A role is saved as a `JoystickIdentity(Guid, Occurrence)` and re-resolved to the session device on every connect and disconnect. A bindings file may declare roles in a `"joystickRoles"` list, exposed as `BindingTable.JoystickRoles`; `IInputRebinder.SaveOverrides` writes the role map into the overrides file (a `JoystickRoles` object) and the next run loads it. **What to update:** nothing; an overrides file without the object loads as before.
- **Added: joystick state.** Devices that are not gamepads (HOTAS sticks and throttles, pedals, wheels) are tracked per device: `IInputService.ConnectedJoysticks` (`JoystickInfo`: device, name, GUID, `JoystickLayout`), `TryGetJoystick`, `JoystickConnected` / `JoystickDisconnected`, `WasJoystickConnectedThisFrame`, and by `DeviceId` plus index `IsJoystickButtonDown`, `WasJoystickButtonPressed/ReleasedThisFrame/ThisTick`, `GetJoystickAxis` and `GetJoystickHat` (a `HatDirection` flags mask), plus `WasAnyJoystickButtonPressedThisFrame(DeviceId)`, one check per device in place of a press check per button. There are no any-joystick reads. A switch held at connect is held with no press edge, as for pads; a disconnect releases with edges. **What to update:** nothing; these are new members with defaults on `IInputService`.
- **Added: joystick raw events.** `RawInputKind.JoystickAxis` / `JoystickButton` / `JoystickHat`, `RawInputEvent.ControlIndex`, `Hat` and `Layout`, and the factories `JoystickConnectedEvent`, `JoystickAxisEvent`, `JoystickButtonEvent` and `JoystickHatEvent`. `SyntheticInputSource` gains `PushJoystickConnected`, `PushJoystickAxis`, `PushJoystickButton` and `PushJoystickHat`. **What to update:** a custom `IRawInputSource` that switches on `RawInputKind` should ignore kinds it does not know.
- **Changed: input recording format is now v4.** `InputRecorder` writes `FormatVersion = 4`: recordings carry joystick connect (with the device layout), axis, button and hat events. `InputPlaybackSource` plays version 2, 3 and 4 recordings; version 1 is still refused with the re-record hint. **What to update:** nothing for existing v2 and v3 recordings, which still play; a v4 recording does not play on an older engine, so re-record on that engine if a tool or CI image still runs one.

### Arcodiant.Empyrean.Input.Glfw

- **Fixed: Windows joysticks read up to 128 buttons.** On a device with more than 32 buttons (a 128-button HOTAS throttle or stick), buttons 32 and up showed as held or flickering at random; they now report their real state. The fix is in the GLFW that `Arcodiant.Vulkan` 0.3.1 ships, which this package now depends on. **What to update:** nothing.
- **Changed: devices without a gamepad mapping are reported as joysticks.** A HOTAS stick, throttle, pedals or wheel used to be logged and ignored; it now connects as `DeviceKind.Joystick` with its name, GUID and `JoystickLayout`, and its axes, buttons and hats arrive as `JoystickAxis` / `JoystickButton` / `JoystickHat` raw events (hat buttons GLFW appends are not repeated as buttons). A joystick whose mapping arrives later reconnects as a gamepad. **What to update:** a raw-event consumer that assumed every non-keyboard device is a gamepad should check `DeviceKind`; the `Empyrean.Input` guide's joystick section has the queries.

## 0.127.0

### Arcodiant.Empyrean.Hosting

- **Code mods load in dependency order.** A mod whose dlls reference another installed mod's entry assembly now loads, and runs both hooks, after that mod; ties are still broken by ordinal folder name, so mods with no dependencies keep their order. A dependency cycle fails the launch with a `CodeModLoadException` listing every mod in it. New `CodeModLoadException.DependencyName` names the other mod in a failure that involves two (null otherwise).
- **A code mod can use another mod's types.** A mod compiled against another installed mod's entry assembly gets that mod's own loaded copy, so the two share types and services; a copy of the provider's dll beside the dependent is never loaded (only entry assemblies are shared, private libraries stay private). New launch failures, each a `CodeModLoadException`: a dependent built against a newer provider than the one installed (compared on `AssemblyVersion`, all four parts, so set `<Version>` on a mod others build against and raise it when you add API), and a mod named like one of the game's assemblies (rename its folder and dll). The unresolved-reference message changed: it no longer says to copy the dll into the mod's folder, it says to install the reference if it is a mod and otherwise reinstall the dependent, and it sets `DependencyName` to the reference.
- **Some mod setups that used to launch now refuse to.** Two mod folders whose names differ only in case (possible on a case-sensitive file system) used to both load; now `Build()` throws a `CodeModLoadException` naming the mod, with `DependencyName` set to the second folder, so rename or remove one. Every dll in a mod's folder and its subfolders, other than a copy of an installed mod's entry dll (which is skipped), is now read at launch, so a dll held open by another program or not readable by the user, or a subfolder the user cannot read, fails `Build()` with a `CodeModLoadException` naming the mod, even for a helper dll the mod never loads.
- **Two code mod load failures now have a different message.** A dll the mod bundles that the entry assembly references and that is present but does not load (corrupt or truncated) already failed the launch; the message now names that file instead of saying the reference could not be resolved, and `DependencyName` is set to the reference. A locked or unreadable entry dll already failed with a `CodeModLoadException`; it is now reported as unreadable, naming the file, instead of as a failure in loading. A corrupt dll that only a helper references still fails on first use.

## 0.126.0

### Arcodiant.Empyrean.Graphics

- **Changed: sky bodies now light traced GI and DDGI by default (`SkyBody.LightsScene`).** The flag is `true` for `SkyBody.Default`, `new SkyBody()`, `default(SkyBody)` and a scene-file body with no `LightsScene` key. The traced-GI gather samples each lit body's disc with one shadow ray per sample, and DDGI probes trace shadow rays toward it into a per-probe visibility buffer, so a small bright body (a full moon, a gas giant) lights the ground smoothly with penumbrae as wide as its disc, and an interior gets it through a doorway directly and by one bounce. Shadows follow `MeshInstance.CastsShadow`. The body bounces once, through a separate body-bounce atlas; the irradiance atlas stays body-free. **What to update:** a scene that has sky bodies renders differently after upgrading under any traced-GI or DDGI preset, and under a reflections preset the lit body's light also reaches reflected surfaces only through DDGI visibility (see the known limits). Set `LightsScene = false` on each body that should stay decorative; it is still drawn in the sky and in reflections, adds no GI light and no rays. In GI and diffuse light the frame equals the same scene without that body, unless it covers a lit body, which it eclipses (before, such a body reached GI as fireflies through the cosine rays). Cost with any lit body: about +0.8 ms for the gather at 1080p on an RTX 5070 Ti (four shadow rays a pixel, whatever the number of bodies) and four shadow rays per lit body per DDGI probe. From this release on, a frame with no lit body runs none of the new passes and costs nothing extra. It is not byte-identical to the previous release's: every traced-GI, AO and DDGI frame changes once in this release (see the entries below), and a scene whose bodies are all unflagged now leaves them out of GI, which the previous release composed. A scene with no body at all is the same as before the feature, except for that once-off change to sample directions and DDGI reads.
- **Added: `SkyBody.LightsScene` and `DdgiProbeVolume.BodyVisibility` and `BodyBounceAtlas`.** The volume allocates `BodyBounceAtlas` only once a lit body lights its scene; `BodyVisibility` (one `Vector4` per probe) is allocated with the volume's atlases and filled once, whether or not a body is flagged. Three public `DdgiGridUbo` fields are replaced at the same offsets: `Pad0` is now `BodyVisibilityBound`, and the two other pad words are `BodyBounceAtlasIndex` and `BodyBounceEnabled`. This is a source break for code that names the old fields, and `StandardShader.DdgiBodyVisibilityBinding` (set 0 binding 13, a storage buffer of one float4 per probe) is public. The raster path reads the camera region's volume.
- **Known limits of sky bodies as lights.** Only the camera region's DDGI grid shadows the body on raster surfaces; other regions read it unshadowed. A traced reflection hit adds a lit body's light only with the camera's DDGI visibility, which lags one frame; under every preset without DDGI (the reflections-only and gather presets included) a reflected surface gets no body light. The pure gather, with no DDGI behind it, shows the body's light on hit surfaces unshadowed, so it over-lights the bounce in a roofed room (use DDGI; the hybrid shadows its gather hits within its distance with DDGI body visibility). Toggling `LightsScene`, or a non-whole origin shift, restarts body visibility. A cube baked from a sky that shows the body double-counts it: bake it without the body or set `LightsScene = false`. A DDGI volume holds at most 2,048 probes. Probes on a surface can leave a thin line at ceiling edges; keep the probe region off surfaces. A flagged 0.5 rad body in DDGI reads 4 to 5 percent above the gather. A moving body's gather trails by about 1.4 frames of travel and settles within 6 frames of stopping.
- **Changed: DDGI frames change.** A probe ray that hits a back face now adds no light and counts as a near hit, and every DDGI surface read weights probes behind the surface down, so rooms under DDGI read somewhat darker and no longer show a probe-spaced diamond pattern or a blue cast on walls and ceilings. DDGI shadows a lit body under a roof where no probe passes the distance test. **What to update:** recapture any pixel hash you pinned of a DDGI or hybrid frame. Under the reflections preset, a body that lights the scene now lights reflected surfaces only where DDGI is present; if you want body light in reflections, add DDGI.
- **Changed: traced GI, AO and DDGI draw bit-exact sample directions.** The per-pixel sample rotation is an integer hash and the direction math compiles with no contraction (`-fp-mode precise`), so a frame no longer depends on which of two programs the driver built a pipeline into; the hybrid frame is also the same every run (an atlas barrier). Every traced-GI, AO and DDGI frame changes once. **What to update:** recapture any pixel hash you pinned. The module gains `tracedPcg3d`, `tracedSampleRotation`, `tracedRotatePoint`, `tracedOrthonormalBasis` and `tracedCosineWeightedDirection` (see the Slang module reference, *Traced sample directions*); compile an entry that calls them with `-fp-mode precise`.
- **Added: sky-body helpers in `empyrean.slang-module`.** `sampleEnvRadianceForGi` and `skyRadianceForGi` (the traced miss without sky bodies), `skyBodySampleDisc`, `skyBodyRadiance` (the drawn, limb-weighted radiance at a disc point, occluded by later bodies), `skyBodyMeanRadiance`, `skyBodySelectLit`, `skyBodyHitIrradiance` and `shadeRayHitSkyBodies`. `shadeRayHit` now adds a lit body's diffuse light. **What to update:** a custom closest-hit shader that calls `shadeRayHit` must declare set 0 bindings 6 and 7 (the sky bodies and their albedo array) and make them visible to its closest-hit stage; nothing else in the shader's bindings changes. A ray-tracing pipeline of your own for traced GI also needs them visible to raygen if its raygen calls the body helpers.

## 0.125.3

### Arcodiant.Empyrean

- **New: `ISceneManager.GetEntityToWorld(entity)`** returns an entity's world matrix: its
  `Transform3D`, its spatial parents and the frame of its scene, composed from the live pose on
  every call like `GetSceneToWorld`, so a fixed-step system sees a pose written earlier in the same
  step. **What to update:** a class that implements `ISceneManager` itself (a test fake, say) must
  add the method.

### Arcodiant.Empyrean.Navigation

- **New: a `Portal` mouth can follow an entity.** Set `Portal.AnchorA` / `AnchorB` and that side's
  `EntryA` / `EntryB` is read in the entity's local frame, through its world transform, every
  fixed step. A crossing toward a bound mouth lands where the mouth is on arrival, and a moving
  bound mouth does not re-plan the portal choice. A bound entity that dies closes the portal.
  **What to update:** if you moved a mouth by hand each step to keep it on a moving vehicle (for
  example a ramp foot under a hull), bind it to the vehicle entity instead, with the entry in
  the vehicle's local frame, and delete the per-step update.
- **New: `NavAgent.ViaPortal`** is the entity holding the `Portal` the agent is routing through,
  while it walks to the near mouth and while it crosses; `null` on a direct route, on arrival
  and when blocked (a crossing paused because the agent lost its `Transform3D` keeps it). **What to update:** if you guessed the chosen portal from the end of
  `NavAgent.Path`, read `ViaPortal` instead. It changes per fixed step, so read it from
  `FixedUpdate` to see every crossing; a short one can start and land within one frame.

## 0.125.0

### Arcodiant.Empyrean

- **Changed: the packages are published on nuget.org**, with the `Arcodiant.Vulkan` binding they depend on. Restore them from the default nuget.org source; no extra feed is needed. If your `NuGet.config` lists other feeds, map `Arcodiant.*` to nuget.org, the whole prefix and not only `Arcodiant.Empyrean*`, so the binding resolves there too (see new-game.md). Remove any private feed you added only for the engine.

## 0.124.0

### Arcodiant.Empyrean

- **Added: report bugs, feature requests and feedback as issues on `Arcodiant/Empyrean-Issues`.** Open them from the web, or with `gh issue create --repo Arcodiant/Empyrean-Issues` from an agent; see reporting-issues.md. A shipped issue is closed as completed with the `landed` label and a closing comment giving the shipped version and the consumer action. **Consumer action:** file new reports as issues; tag workarounds with the issue URL or number; after an upgrade, list your `landed` issues and read each closing comment (see *Upgrading* in new-game.md).

### Arcodiant.Empyrean.Graphics

- **Changed: depends on `Arcodiant.Vulkan 0.2.1`.** The binding's code is the same as `0.2.0`. Only its packaging changed: it has no repository URL, it has an icon, and its symbols ship as a deterministic `.snupkg`. **What to update:** nothing in code, but `Arcodiant.Empyrean.Graphics` now depends on `Arcodiant.Vulkan` 0.2.1, so a package source your NuGet feeds list must provide that version, or restore fails.
- **Fixed: `IWindow.ContentScaleChanged` no longer fires when the window is created on a display not at 100%.** The scale read at creation is the initial value, as documented, and is not raised as a change. **What to update:** nothing, unless your code relied on that first event to pick up the scale; read `IWindow.ContentScale` after initialisation instead.

## 0.123.1

### Arcodiant.Empyrean.Graphics

- **Changed: depends on the stable `Arcodiant.Vulkan 0.2.0`.** Earlier releases pinned a `0.1.2-alpha.*` prerelease (so packing this stable package warned `NU5104`, and every consumer's graph carried a prerelease). 0.2.0 has the same Linux loading as `0.1.2-alpha.0.43`, which 0.122.4 shipped: `libvulkan.so.1` for the loader and the packed `runtimes/linux-x64/native/libglfw.so.3` for GLFW. **What to update:** nothing, unless your own project references `Arcodiant.Vulkan` directly at an alpha; move it to `0.2.0` (its `CHANGELOG.md` lists the API breaks since `0.1.1`, all of which the engine already absorbed).

## 0.123.0

### Arcodiant.Empyrean

- **Added: `EngineMetrics.ClusterOverflows` (`engine.lighting.clusterOverflows`) and `EngineMetrics.MaxClusterLights` (`engine.lighting.maxClusterLights`).** Two frame gauges from `Empyrean.Graphics`' clustered lighting: the clusters touched by more than 64 lights summed over the frame's views, and the busiest cluster's light count. A steady 0 overflow is healthy; above 0 some cluster is dropping its dimmest lights. Published by `RenderPipelineSystem`, so a headless `IOffscreenRenderer` host has the counts but no gauge. **What to update:** nothing; add them to a diagnostics HUD if you light a dense scene.

### Arcodiant.Empyrean.Graphics

- **Added: Forward+ clustered lighting.** A lighting set holds up to **256** point and spot lights (`LightingLimits.MaxDynamicLights`), and the raster `Lit` and `Pbr` shaders shade every light whose range reaches a pixel, up to **64 per cluster** (`LightingLimits.MaxLightsPerCluster`), instead of 16 points and 16 spots. Every camera view in the `Standard`, `PixelView`, `StandardHdr*` and traced presets builds a 16 x 9 x 24 cluster grid (log depth slices for perspective, linear for orthographic, so a top-down camera works) at set 0 bindings 8 and 9 (`StandardShader.ClusterGridBinding` / `ClusterIndexBinding`). A cluster over 64 lights drops its dimmest; new gauges `EngineMetrics.ClusterOverflows` and `MaxClusterLights` and a one-time warning (event 2180) report it. Over 256 lights the farthest are left out with a one-time warning (event 2177). Cameras with equal `Order` and the same mode now draw in entity-id order, not storage order. **What to update:** nothing on a preset. The grid is built in a compute stage ahead of each world pass, measured at 0.19 ms for 256 lights at 2560 x 1440 on an RTX 5070 Ti (see the lighting guide's *Many lights* section).
- **Changed: traced hits and lit billboards still shade only the nearest 16 lights.** Traced reflection, GI and DDGI hits and `billboard_lit` read the first 16 entries of the light list (points and spots together, nearest the camera first), where they used to read 16 of each kind. Raster surfaces are unaffected. At 16 or fewer lights output is bit-identical. **What to update:** nothing; do not rely on a far light appearing in a mirror.
- **Changed (pipelines you compose yourself): a pipeline with `AddSceneRender` and no clustered stage shades the nearest 16 lights on raster surfaces.** `ClusteredLightCullingStage` is now public but has no public constructor: `RenderPipelineBuilderExtensions.AddClusteredLightCulling(targetExtent)` adds it, and throws if asked for a different `targetExtent` from the stage already composed. **What to update:** call `builder.AddClusteredLightCulling()` before the first `AddSceneRender` to shade every light in range as the presets do. It is idempotent, and throws if a `SceneRenderStage` is already composed. One stage builds every camera's grid against one extent, so in a pipeline that also draws a camera into a render target of another size (minimap, portal, render-to-texture) only that mismatched pass falls back to the nearest 16; opting in is still safe, and `targetExtent` pins the extent when the world pass is one fixed size. One frame builds at most 8 views (`ClusteredLightCullingStage.MaxViews`): every Mode3D camera with a viewport area in an active scene counts once per view (each XR eye), whether or not a pass draws it, taken in draw order (`Camera.Order`), so past eight the cameras drawn last fall back to the nearest 16 with a one-time warning (event 2181). A camera's farther `CameraDepthBand` passes also shade the nearest 16 by design, so with `FartherBands` only the nearest band gets every light in range.
- **Added: `GpuLight`, `GpuLightKind`, `LightingLimits.MaxDynamicLights` (256) and `StandardShader.LightListBinding` (set 0 binding 10, a storage buffer).** One 80-byte std430 entry per point or spot (`Position`, `Radius`, `Color`, `Intensity`, `Direction`, `Mask`, `CosOuter`, `CosInner`, `ShadowIndex`, `ShadowTanHalfFov`, `Kind`), sorted nearest the camera first, with the live count in `LightingFrameData.LightListCount` (offset 28). Binding 10 rather than 1 because binding 1 is the ray-tracing geometry table. A pipeline that declares `LightingDescriptorSetLayout` at set 0 gets bindings 8, 9 and 10 automatically; `ParticleRenderStage` lit pipelines and `billboard_lit` bind the list at set 2 binding 10.
- **Breaking: the point and spot arrays left `LightingFrameData`.** `Points`, `Spots`, `PointLightCount`, `SpotLightCount`, `PointLightArray`, `SpotLightArray`, `LightingLimits.MaxPointLights` and `MaxSpotLights` are removed. The block is **944 bytes** (was 2736); every offset after 160 is 768 lower (`Sky` 560, `Fog` 736, `Ambients` 864). **What to update** for a custom standard-shader pipeline: (1) re-copy the lighting UBO block from `standard_shading.slang` (drop `pointLights[16]`, `spotLights[16]` and the two counts; offset 28 is `lightListCount`); (2) declare `StructuredBuffer<GpuLightData> lightList` at set 0 binding 10 and, for Forward+, the cluster grid and index buffers at bindings 8 and 9, then walk the cluster's indices, branching on `kind` (or loop `[0, min(lightListCount, 16))` for the 16-light behaviour); (3) a pipeline with its own set 2 for billboard-style lighting adds storage binding 10; (4) C# that read `Points` / `Spots` reads the light list instead. Recompile your Slang shaders against the rebuilt `empyrean.slang-module`.
- **Added: `FragContext.clusterFragCoord` in `empyrean.slang-module`.** The fragment's `SV_Position`; the three-argument `makeFragContext` fills it, and `shadePbr` / `shadeLit` use it to find the fragment's cluster. The deprecated one-argument `makeFragContext` supplies none and shades the nearest 16 list entries. **What to update:** a custom fragment shader that builds its own `FragContext` should pass the fragment position so it gets the clustered lights.
- **Added: up to four shadow-casting point lights per lighting set (`ShadowOptions.MaxPointCasters` 1 to 4).** The option used to cap at one cube in practice; each caster now has its own bindless cube (24 MiB at 1024, up to six face passes a frame, one fewer for each face no camera of the set can see). Casters are chosen from every `CastsShadow` light in the light list (not just the nearest 16), nearest first with hysteresis. Raise `MaxPunctualShadowFaces` to at least 6 per cube (24 for four). The default (one caster, 10 faces) renders as before. **What to update:** `MaxPointCasters` used to be only a warning threshold, so a game that already set it above 1 now silently gets real cubes (24 MiB each and up to six face passes each, competing with spot maps for `MaxPunctualShadowFaces`): set it back to 1, or raise the face budget and budget the memory.
- **Added: `PointShadowCaster` and `ILightingService.GetPointShadowCasters(sceneId, Span<PointShadowCaster>)`,** an allocation-free list of this frame's point casters (`Entity`, `Slot`, `ListIndex`, `Position`, `Range`) in rank order; `SetPointShadowCube` is called by the render pipeline, not a game. `TryGetPointShadowCaster` returns the first. **Breaking: `ILightingService.PointShadowHeapIndex`, `LightingFrameData.PointShadowParams` and `PointShadowCubeIndex` are removed.** **What to update:** C# has no replacement for the heap index (no public API returns the light list); use `GetPointShadowCasters` for which light holds which cube (`Slot`, `ListIndex`) and let the engine's shaders sample it. A custom shader reads the cube's heap index from its light's `GpuLightData.shadowIndex` in the binding-10 light list; a shader that read `pointShadowParams` indexes the light list instead.
- **Removed: the "Scene has N point lights" (2020) and "N spot lights" (2086) warnings.** The light list keeps every light up to 256, so nothing past 16 is dropped on the raster path. The real cut still warns (2177). **What to update:** nothing; drop any log filter keyed on those two ids.
- **Changed: `SceneRenderStage`'s `pointShadowSource` constructor parameter is ignored.** Point-shadow cubes are read through `GpuLight.ShadowIndex`, not through that source. **What to update:** nothing; passing it is harmless.
- **Known limit: traced reflections need a sky or environment.** Under `StandardHdrRayTracedReflections` the traced radiance reaches the specular term only where a `ProceduralSky` or `EnvironmentLight` is bound, so a mirror in a sky-less scene reflects nothing (unchanged; now documented). **What to update:** add a dim `ProceduralSky` to indoor scenes with a mirror.

## 0.122.4

### Arcodiant.Empyrean.Graphics

- **Changed: the Vulkan loader and GLFW load on Linux.** `Arcodiant.Vulkan` (now `0.1.2-alpha.0.43`) opens `libvulkan.so.1` (then `libvulkan.so`) on Linux and ships a `linux-x64` GLFW 3.4 as `runtimes/linux-x64/native/libglfw.so.3`, and the engine's own GLFW calls (window content scale, the GLFW error text) resolve to that same file. No system GLFW `-dev` package is needed; the Vulkan loader itself still comes from the GPU driver. **What to update:** nothing on Windows. Code of yours that declares its own `DllImport("glfw")` for a function the binding doesn't wrap must call `Vulkan.GlfwNative.RegisterResolver(typeof(SomeTypeInYourAssembly).Assembly)` once before the first such call, or it will not find GLFW on Linux; an assembly that already has a `DllImportResolver` (a second one throws) calls `GlfwNative.Resolve(name)` from it instead. Linux is a test host for the engine, not yet a supported consumer platform.

### Arcodiant.Empyrean.Input.Glfw

- **Changed: the GLFW clipboard loads on Linux.** `glfwGetClipboardString` / `glfwSetClipboardString` resolve to the `libglfw.so.3` that `Arcodiant.Vulkan` ships for `linux-x64`, rather than the runtime's probe for a system `libglfw.so`. **What to update:** nothing.

## 0.122.3

### Arcodiant.Empyrean.Graphics

- **Changed: lit normals are shaded with the inverse-transpose of the world matrix, so a mesh with a non-uniform scale is lit correctly.** The standard, skinned, shadow, motion-vector and cutout-prepass vertex shaders used the plain upper 3x3, which skews normals under any non-uniform `Transform3D.Scale`, with or without a rotation. **What to update:** nothing in your code, but a lit mesh (or billboard) with a non-uniform scale looks different, now correct, so re-judge any golden frame or hand-tuned lighting that compensated. Rotation with uniform scale shades as before, though the written normal targets can move by one half-float step on rotated geometry. A bone with a non-uniform scale in a skinned rig still skews its normals.
- **Added: Slang `transformNormal(c0, c1, c2, n)` in the packaged `empyrean.slang-module`.** The world-space normal of a mesh-space normal under a world matrix given by its three 3x3 columns: three cross products and the determinant's sign, no matrix built or inverted, unnormalised. **What to update:** a custom vertex stage that carries a normal with `mat3(world) * n` should call it to match the engine under a non-uniform scale. See `slang-module/vertex-terms.md`.
- **Changed: exponential and exponential-squared distance fog with a `HeightFalloff` levels off along a rising ray.** Past the point where the ray's exponent reached 40 (`40 / (HeightFalloff * sin elevation)` units out) the optical depth grew again and tended to total fog; it now stays at its closed-form limit. **What to update:** nothing, but frames with strong falloff and long upward sightlines are less fogged than before. The same change is in the GLSL `empyreanFogFactor` and the Slang `fogFactor`. A ray that descends far below the base height from a camera far above it is still underestimated.
- **Added: `DdgiProbeUpdateStage.LastFrameSeed`.** The frame seed the update stage pushed for `ddgiRayDirection`, wrapped by a period so the probe ray rotation keeps varying after about 70 hours of uptime. **What to update:** a custom stage that recomputes the DDGI ray directions must read `LastFrameSeed`, not `LastFrameIndex`, which stays the raw count of executes.
- **Changed: compiling a custom shader against the packaged `empyrean.slang-module` no longer sees a build path in the module.** The module is byte-identical for identical sources in any directory. **What to update:** nothing.

## 0.122.0

### Arcodiant.Empyrean.Physics

- **Changed: a `Hinge` with some but not all of `Axis1`, `Normal1`, `Axis2`, `Normal2` set builds no constraint.** It logs warning 9013 `HingeAxesPartlySet`, naming the joint, once each time it goes that way; its bodies are not joined and `TryGetJointLoad` returns false. A hinge with both axes and no normals used to build and work; it is now refused, so its bodies come apart at the next step. **What to update:** set all four of `Axis1`, `Normal1`, `Axis2`, `Normal2` on every hinge (or none of them, for a hinge that turns freely and logs 9012). Completing the axes of a refused hinge builds it and wakes its bodies.
- **New: translation springs and soft limits on `SixDof`.** `Joint.LinearSpringFrequency` / `LinearSpringDamping` spring a `SixDof`'s free translation axes back to its anchors; `Joint.LimitSpringFrequency` / `LimitSpringDamping` make its translation limits soft. Editing them on a live joint rebuilds it at the next collision update, keeping poses and velocities. A spring pulls toward the rest pose (angle 0, `Axis2` / `Normal2` lined up with `Axis1` / `Normal1`), not toward the pose the bodies were authored in. On any other kind they log a warning (`JointTranslationSpringUnsupported`, event 9010). See *Translation springs and soft limits* in the joints guide.
- **New: soft joints.** `Joint.SpringFrequency` (Hz, 0 = rigid) and `Joint.SpringDamping` (ratio) put a spring on a `SwingTwist`'s swing and twist or a `Hinge`'s axis, pulling toward the joint's rest pose inside its limits. Other kinds stay rigid and log a warning. `JointSpring.FrequencyFromStiffness` and `JointSpring.DampingRatioFromDamping` convert from N·m/rad and N·m·s/rad, given each body's inertia about its own centre of mass. Editing either field on a live joint takes effect at the next collision update (once a frame; an edit made inside `FixedUpdate` misses the steps left in that frame) and keeps poses and velocities. A long stack needs raised solver steps: see *Springs* in the joints guide.
- **Changed: a rebuilt joint wakes its bodies.** Any `Joint` edit that rebuilds the constraint now wakes both endpoints, so it takes effect at once on sleeping bodies instead of when something next disturbs them.
- **New: joints that tear at a load.** `Joint.BreakForce` and `Joint.BreakTorque` (0 = never). The first fixed step past either is the joint's last: the constraint is gone before the next step, the joint's entity is destroyed, and `IPhysicsEvents.JointBroken` goes out once at end of frame with a `JointBrokenEvent` of values (`Joint`, `A`, `B`, `Force`, `Torque`). Tuning a threshold live keeps the constraint. Pyramid and elliptical swing limits and a `SixDof` translation limit with its rotation not fully locked read in bursts, so they compare a 0.5 s mean and break late (0.35 s at twice the threshold); every other joint, a locked translation axis alone and a soft translation limit with rotation locked included, breaks on the first step. The joints guide has the table and how much headroom to rate with. **A woken stack spikes:** a stack that has settled and slept can read about 4 times its weight half a second after something wakes it, with no added force, so a rating under 4 times the working load is not safe across a wake unless the stack stays awake. Cause not yet understood. A handler of `JointBroken` that throws no longer repeats the events: `Flush` runs every handler and rethrows at the end (an `AggregateException` when several threw). **What to update:** a game that polled `TryGetJointLoad` to tear joints can set the thresholds instead; an `IPhysicsEvents` implementation of your own needs the new event.
- **Changed: destroying a joint's entity takes it out of the solver at once and wakes both bodies.** A joint destroyed from a fixed-step system used to hold until the next collision update, and a sleeping pair stayed asleep with nothing holding it. Every constraint removal, whether by break, destroy, a re-point or an endpoint leaving, now wakes what is left of its endpoints. **What to update:** delete any workaround that waits a step after destroying a joint.
- **New: solver step counts.** `PhysicsOptions` (`Empyrean:Physics`: `VelocitySteps` 10, `PositionSteps` 2, `CollisionSteps` 1) sets every Jolt world's counts; `ICollisionWorlds.SetSolverSteps(sceneId, SolverSteps?)` / `GetSolverSteps` override them per scene group and survive the world's re-create; `Joint.VelocitySteps` / `PositionSteps` (0 = world default) override per joint and change live at the next collision update, without a rebuild. A joint's count is at most 255 (the solver keeps a byte): a higher value is clamped to 255 and logs `JointStepsClamped` (event 9009), once per count per edit or build, and a negative reads as 0; a larger count goes on the world. An override set through a linked scene is lost when its root's activation changes (set before the root activates it stays on the scene's own world, which the bodies leave), and an override goes when its scene is removed. **What to update:** set solver steps after the root has activated, and set a count above 255 with `SetSolverSteps`. **Changed (backend authors):** `ICollisionWorldBackend` gains `SetSolverSteps` and `SetConstraintSteps` as default no-op methods; `JointDefinition` gains `VelocitySteps` / `PositionSteps`. **Changed (`ICollisionWorlds` implementers):** two new members.
- **New: read how hard a joint is working.** `IRigidBodies.TryGetJointLoad(Entity joint, out JointLoad load)` returns the force and torque a joint carried over the last fixed step, for every `JointKind`: the load on body A, in A's joint frame, torque about A's anchor. See the joints guide for the frame, the sign and the ordering rule. A kind with unset axes reads its load in body A's own axes, and a `Hinge` with none of `Axis1`, `Normal1`, `Axis2` and `Normal2` set turns freely and logs event 9012 `HingeWithoutAxis`, naming the joint; a rebuild from a spring or limit edit keeps the load, and any edit of an endpoint, the kind, an anchor or an axis restarts it; with several collision steps a load is in A's frame at the start of the last collision step. **Changed (backend authors):** `ICollisionWorldBackend` gains `bool TryGetConstraintLoad(ConstraintHandle, out JointLoad)`; it defaults to false, so a backend that does not simulate needs no change, but one that simulates and leaves it so never fires `BreakForce`. `ICollisionWorldBackend` also gains `bool TrySetConstraintSpring(ConstraintHandle, in JointDefinition)` (default false: the world then rebuilds the constraint), and `JointDefinition` gains the spring and break fields. **Changed (`IRigidBodies` implementers):** `IRigidBodies.TryGetJointLoad` has no default, so an implementation of your own must add it. A joint whose endpoints resolve in different collision worlds still defers and retries, and now logs a warning once (`JointSpansWorlds`, event 9011), again only after its endpoints have met.

### Arcodiant.Empyrean.Physics.Jolt

- **New: the Jolt backend reports joint loads.** It caches each constraint's force and torque after every step, for `IRigidBodies.TryGetJointLoad`. A step allocates nothing for it. It also clamps a joint's solver step counts to 255 (the constraint keeps a byte; `JointStepsClamped`, event 9009), sets a `Hinge` spring live and a `SixDof`'s translation springs and soft limits on build, and compares a 0.5 s mean of the load, not one step, for the joints whose per-step reading spikes. No consumer action; see the `Arcodiant.Empyrean.Physics` changelog.

## 0.121.1

### Arcodiant.Empyrean.Geometry

- **New: `MeshSlicer` plane-slices a closed mesh into two capped halves.**
  `MeshSlicer.Slice(MeshData<PositionUvNormalVertex> mesh, Plane plane, SliceOptions options = default)`
  returns a `SliceResult`: `Status` (`SliceStatus.Sliced`, `Missed` with `MissedSide`, or
  `OpenInput`), the `Positive` and `Negative` halves, the cut's `Loops` (`CutLoop`: `PlanePoints`,
  `Points`, `IsHole`) and the plane basis (`PlaneOrigin`, `PlaneU`, `PlaneV`, `PlaneNormal`). Each
  half keeps the input's submeshes in order and appends the cap as one more submesh; caps are
  triangulated with holes, flat-shaded and planar-UV'd (`SliceOptions.CapUvTileSize`, else fitted to
  the cut). An open input comes back split but uncapped as `OpenInput`. `SliceOptions.Tolerance`
  sets how close to the plane counts as on it. Pure and thread-safe: call it from `Task.Run`.
  **What to update:** nothing; additive.

## 0.121.0

### Arcodiant.Empyrean.Input

- **Changed: an XR controller button press counts for `WasAnyInputPressedThisFrame`**, like a gamepad button, so "press any key" splash skipping works with only controllers. A button held as the hand connects, and trigger, grip and stick movement, do not count.
- **Added: XR controllers and hand poses on `IInputService`.** `TryGetHandPose(TrackedHand, HandPoseKind, out TrackedPose)` (grip or aim; position, orientation, linear and angular velocity, `TrackingFlags`, and a derived `TrackingState` of `Tracked`, `OrientationOnly` or `Lost`), `IsHandConnected`, `GetHandProfile`, `IsXrButtonDown` with the `WasXrButtonPressed/ReleasedThisFrame/ThisTick` set, `GetXrAxis` and `GetXrStick`, all addressed by `TrackedHand` (no "any hand" form). New types `TrackedHand`, `HandPoseKind`, `TrackedPose`, `TrackingFlags`, `TrackingState`, `TrackedNode`, `RawPoseEvent`, `XrButton` and `XrAxis` (**thumbstick Y is positive up**, unlike a gamepad's), `DeviceKind.XrController`, and `DeviceId.LeftHand` / `RightHand` / `ForHand`. `IRawInputSource` gains the default members `PoseEventCount` and `DrainPoses`, so an existing source compiles unchanged. A pose alone never connects a hand; lost tracking keeps the last pose with `State == Lost`; a steady-state frame allocates nothing. `SyntheticInputSource` gains `PushHandConnected`, `PushHandDisconnected`, `PushHandPose`, `PushXrButton`, `PushXrAxis` and `PushXrStick`. **What to update:** nothing for a game without XR. A hand-written `IInputService` need not change (the new members have defaults).
- **Added: XR bindings.** `XrButtonBinding`, `XrAnalogBinding`, `XrStickDirectionBinding` and `XrAxisBinding`, each over an `XrHandSelector` (`Left`, `Right`, `Either`), with the `bindings.json` types `xrButton`, `xrAnalog`, `xrStick` and `xrAxis`. They rebind, persist and show prompts like the pad bindings: `GlyphIds` gains `xr.<hand>.<control>` ids (a public contract), `IBindingDisplayFormatter.Format(binding, xrProfile)` names face buttons from the interaction profile ("Right Primary (A)" on Touch), and `CaptureFilter` gains `AcceptXrButtons` and `AcceptXrAxes` (both false). `PlayerInputTrackingService` reports `XrController` as the last-used kind on a button press or a stick, trigger or grip past the activity threshold. **What to update:** a custom `IBindingDisplayFormatter` need not change.
- **Added: `IHapticOutput`, `IHapticBackend`, `HapticPulse`, `HapticRecorder` and `AddHapticRecorder()`:** a per-device haptics seam. Games inject `IHapticOutput`; `AddEmpyreanInput` and `AddInputPlayback` register it as a router over every registered `IHapticBackend`: each `Pulse` / `Stop` goes to the first backend whose `Supports(device)` is true and to no other, the game's backends first and the engine's own (the XR hands) after them (a second backend claiming the same device is logged once as shadowed, event 7007), and `Supports` is true when any backend supports the device. With no backend the call is dropped. `HapticRecorder` is not a backend: `AddHapticRecorder()` adds it beside the backends, and the router tells it of every call once, whichever backend plays it, including calls to unsupported devices. **What to update:** a game with its own haptics registers it as `services.AddSingleton<IHapticBackend, T>()`; nothing replaces the `IHapticOutput` slot.
- **Added: `HapticBackendKeys.Engine`:** the service key an engine package registers its `IHapticBackend` under so the router asks it after every game backend. The XR backend uses it; a game does not.
- **Changed: input recording format is now v3.** `InputRecorder.Record` has `RawPoseEvent` overloads, and recordings carry tracked-hand poses and XR button and axis fields. `InputPlaybackSource` replays poses through `PoseEventCount` / `DrainPoses`. Version 2 recordings still play; version 1 is still refused with the re-record hint. **What to update:** re-record only if you want XR data; a v3 recording does not play on an older engine.

### Arcodiant.Empyrean.Ui

- **Changed: an XR controller button press skips a `SplashSkip.AnyInput` splash**, like a key, mouse button or
  gamepad button, since `WasAnyInputPressedThisFrame` now counts it. **What to update:** a VR game that added a
  `SplashSkip.Action` binding only so controllers could skip can drop it.

### Arcodiant.Empyrean.Xr

- **Added: tracked controllers and hand poses.** Under `UseXrHost` the headset's controllers now arrive as input (an `IRawInputSource` beside the window's), so `IInputService.TryGetHandPose`, the XR buttons and axes and the XR bindings (see the `Empyrean.Input` changelog) work with an XR runtime. Each hand's grip and aim are located at the frame's predicted display time, with linear and angular velocity, so a pose read at frame n is the hand at frame n's display time. A hand disconnects and reconnects when its interaction profile changes. **While the session is not Focused, every controller control reads released and zero**, on both runtimes, and the profiles stand. **`AddXrControllerInput()` is a separate call from `AddEmpyreanXr()`:** `UseXrHost` calls it; a hand-built composition calls it after its input backend. With `Runtime = None` nothing is registered.
- **Changed: a hand no longer reads tracked and frozen when it can't be located.** With no XR frame (headset off), while the session is not Focused, or when the runtime can't locate the hand, `IInputService.TryGetHandPose` returns the held pose with every tracking flag clear, so it reads `TrackingState.Lost`; the synthetic runtime locates hands with no valid flags while unfocused, as OpenXR does. Code that took a held `Tracked` pose while the menu was up or the headset was off now sees `Lost`.
- **Added: XR haptics.** `IHapticOutput` pulses on `DeviceId.LeftHand` / `RightHand` reach the runtime (`FrequencyHz = null` is the runtime default; a zero duration is the shortest pulse). `AddXrHapticOutput()`, separate from `AddXrControllerInput()` and called by `UseXrHost` beside it, adds an engine `IHapticBackend` for the two hands to the `Empyrean.Input` router. It replaces nothing: a game's own backends and a `HapticRecorder` stay registered, and the router asks the game's backends before the engine's, so a game backend that claims a hand takes it, whether registered before or after `AddXrHapticOutput()` or under `UseXrHost`. With `Runtime = None` the backend supports no device, so nothing active is added.
- **Added: `XrHand` and `IXrHands.TryGetWorldPose`.** A game-authored entity under `XrOrigin` with an `XrHand { Hand, Pose }` follows that hand's grip or aim pose; lost tracking or a disconnect leaves its transform alone. `IXrHands.TryGetWorldPose(hand, kind, out TrackedPose)` returns the pose and velocity in world space (linear velocity rotated and scaled by the origin; angular velocity rotated only; the origin's own motion is not added), for throwing. With `Runtime = None` it resolves (always false), but the hand service stays out of the service list, so the desktop's service order is unchanged.
- **Changed for custom backends: `IXrRuntime`** gains the controller seam: `SyncInput`, `LocateHand` (velocity at an explicit display time; **false for a display time of 0 or less**, with no controller, or when lost), `TryReadButton` / `TryReadAxis`, `GetInteractionProfile` with `InteractionProfileVersion`, and `ApplyHaptic` / `StopHaptic`. A third-party `IXrRuntime` must implement the new members. `Empyrean.Xr` now references `Empyrean.Input`.
- **Added to the synthetic runtime:** `ISyntheticXrRuntime.SetHand` and `HandScript` (a `Func<long, TrackedHand, SyntheticHandState>` of the **raw XR display time**, unlike `HeadPoseScript`'s frame number) with `SyntheticHandState`; a control set to null is one the profile lacks. Synthetic haptics follow OpenXR: a pulse plays only while the session is Focused and the runtime is not lost, and `ISyntheticXrRuntime.LastHaptic(hand)` reports the last one played. The runtime records nothing itself; a `HapticRecorder` sees each `IHapticOutput` call once, played or not. A custom `ISyntheticXrRuntime` must implement the new members. **Fixed:** the synthetic `LocateHand` now returns false for a display time of 0 or less, as the OpenXR runtime does.
- **Known limit:** the debug overlay (screen-space UI) does not fuse in the headset; show state on a world-space surface. In a headset pass of the controllers sample, an object the sample moved itself while the origin moved appeared to trail the hand by about a frame; the cause is not yet known.

### Arcodiant.Empyrean.Xr.OpenXr

- **Added: OpenXR controllers and haptics.** The runtime creates one action set with ten actions and suggests bindings for the Touch (`/interaction_profiles/oculus/touch_controller`), Index (`/interaction_profiles/valve/index_controller`) and simple (`/interaction_profiles/khr/simple_controller`) profiles before the session is created, syncs them only while the session is Focused (otherwise every control reads released and zero), and reports a changed interaction profile. **Control gaps:** Menu on Index; Primary, Secondary, Grip and the thumbstick on the simple profile; Menu on the Touch right hand. Such a control reads released and zero. If the action set cannot be created the session runs without controllers, with an error logged.
- **Added: hand poses and haptics.** `LocateHand` locates each hand's grip and aim, with linear and angular velocity, in the app reference space at the display time passed (false for 0 or less). OpenXR's location and velocity flags map to `TrackingFlags`, so a covered controller reads `OrientationOnly` or `Lost`, never `Tracked`. `ApplyHaptic` / `StopHaptic` play and stop pulses per hand: `FrequencyHz = null` is the runtime default, and a zero duration is the runtime's shortest pulse. Run on a Rift CV1 (Touch) only; Index and the simple profile are checked against the layout, not on hardware.
- **Added: `UseXrHost` calls `AddXrControllerInput()` and `AddXrHapticOutput()`**, so the controllers and haptics need no further wiring, and a game's own `IHapticBackend` registered in `ConfigureServices` keeps working beside the XR one. A hand-built composition calls both, `AddXrControllerInput()` after its input backend.
- **Fixed:** the reference-space-change event was never recognised (its structure type was wrong), so `IXrSession.ReferenceSpaceChanging` could not fire from a real runtime. It is now recognised.

## 0.120.2

### Arcodiant.Empyrean.Graphics

- **Changed: compiling a custom shader against the packaged `empyrean.slang-module` needs `slangc` 2026.17.** The module is rebuilt with `slangc` 2026.17 (module version 28, Vulkan SDK 1.4.363 line). **What to update:** use that compiler, then recompile your Slang shaders. A `slangc` that doesn't match the module can crash on `import` with no message rather than report a version error, in either direction, so check `slangc -version` against the module's compiler (`slangc -get-module-info`). See `docs/guides/shaders.md`.

## 0.120.0

### Arcodiant.Empyrean

- **Guides: startup loading with a splash.** `init.md` and `engine-model.md` say a bootstrapper's
  `Initialise` is for cheap setup and the first level's load belongs in the splash `ThenEnter`. No API change;
  a game without a splash loads in bootstrappers as before.
- **`TransitionPlan.HoldLeaving`.** An optional `Func<bool>` polled once per frame during
  `Leaving`: the phase lasts at least `LeaveDuration` and until it returns `false`. `null` (the default)
  behaves as before. It is how a sequence of unknown length (a startup splash) plays over a load.

### Arcodiant.Empyrean.Graphics

- **Added: `IScreenPrimitives.DrawArc`, `DrawConvexPolygon` and `DrawRadialGradient`.** An anti-aliased arc (radians, 0 at the top, positive clockwise, butt caps; one colour or a start and end colour along the sweep), a filled convex polygon of 3 to 16 points (each interior pixel drawn once, so a translucent fill shows no seams; an overload adds a round-joined outline) and an elliptical radial gradient (an overload adds a middle stop). Alpha-blended, no texture, batched with the overlay's rects, no per-call allocation. They are default interface members that draw nothing: **what to update:** a custom `IScreenPrimitives` (or a decorator) overrides or forwards them. See *Arcs, convex polygons and radial gradients* in `docs/guides/immediate-drawing.md`.

### Arcodiant.Empyrean.Hosting

- **Guide: startup order with a splash.** `AGENTS.md` notes the loop draws nothing until
  `Initialise` returns, so with `AddSplashScreens` the first level loads in `ThenEnter`, not a bootstrapper.
  No API change.

### Arcodiant.Empyrean.Input

- **Added: `IInputService.WasAnyInputPressedThisFrame()`**. True on the frame any key, mouse button or gamepad button goes down; pointer motion, wheel and stick or trigger movement do not count. A default interface member returning `false`, so a custom `IInputService` keeps compiling. **What to update:** nothing; use it for "press any key to skip".

### Arcodiant.Empyrean.Ui

- **`SplashSequenceBuilder.AddPage(Func<IServiceProvider, ISplashPage>)` and `SplashSequenceBuilder.Services`
 .** `AddPage(factory)` adds a page built from the container when the sequence is created, for a page that
  needs options as well as services. `Services` is the `IServiceCollection` the sequence is registered on, so a
  page extension can register what its page needs in the same call.
  Nothing to update: a builder is made by `AddSplashScreens` (its constructor is internal) and configured inside it.
- **Splash starts on the first frame.** The sequence now starts in its first `Update`, so
  the first presented frame is page 0 and the first stage loads behind it. Nothing to call; a game with no
  `AddSplashScreens` is unchanged.
- **Splash sequences.** `services.AddSplashScreens(splash => splash.AddPage(...).WhileLoading(...).SkipOn(...).ThenEnter(...))`
  plays an ordered list of `ISplashPage`s from startup over the load of your first stage, then hands off
  through `IGameModeTransitions`. New public types: `ISplashPage`, `SplashPageTiming`, `SplashFrame`, `SplashSkip`
  and `SplashSequenceBuilder`. Pages draw opaque as a function of `SplashFrame.Time`; the stage owns the fade
  colour and the skip. If the first stage's load fails, the sequence stops drawing (pages and fade colour) and
  leaves the splash stage current with `IGameModeTransitions.Failed` raised: handle `Failed` and put up an
  error or menu stage, or request a retry. A game with no `AddSplashScreens` is unchanged. See
  `guides/splash-screens.md`.
- **Built-in splash pages.** `splash.AddImagePage(new ContentPath("logo.png"), o => ...)` shows a
  logo with `Fit`, `Margin`, `Background`, `Timing` and an optional `Caption` (`ImageSplashPageOptions`, `ImageSplashPage`);
  `splash.WhileLoading(o => ...)` adds a loading page bound to `TransitionProgress` with a caption, rotating tips and a
  bar or ring spinner (`LoadingSplashPageOptions`, `LoadingBarStyle`, `LoadingSplashPage`). Additive; the existing
  `WhileLoading(ISplashPage)` overloads are unchanged. See `guides/splash-screens.md`.
- **Added: `IUiService.DrawArc`, `DrawConvexPolygon` and `DrawRadialGradient`,** each with its overload, forwarding to the `IScreenPrimitives` calls of the same names in `Arcodiant.Empyrean.Graphics` (arcs, filled convex polygons with an optional outline, elliptical radial gradients with an optional middle stop). **What to update:** a custom `IUiService` implementation adds the six members.

## 0.119.0

### Arcodiant.Empyrean

- **Added: `AddService<TInterface, TImplementation>(services, listEntry)`, a public overload.** Registers a lifecycle service the way `AddService` does, but you supply the `IService` entry the game loop sees: `listEntry` is a `Func<IServiceProvider, IService>`, so a package can list an inert stand-in while the real thing is unavailable. It keeps the first-wins slot guard and the startup report of a dropped registration. **Consumer action:** none; use it only when a service should join the lifecycle conditionally.
- **Added: `EngineContent.TonemapLinearFragmentShader`,** the embedded tonemap that leaves colour linear, used for an sRGB output (see the `Empyrean.Graphics` changelog).
- **Added: `EngineMetrics.MirrorFramesSkipped` (`engine.mirror_frames_skipped`).** A Gauge holding the frames since startup that rendered their views (an XR headset) but not the desktop mirror, because the window had no image ready. `Empyrean.Graphics` publishes it; it stays 0 without per-view rendering and is not on the F3 HUD. **Consumer action:** none; read it to see how often a slow monitor drops the mirror.

### Arcodiant.Empyrean.Graphics

- **Added: XR presentation, the multi-view render pipeline.** `IViewTargetProvider` and `ViewTarget`: a registered provider gives `RenderPipelineSystem` one external target per view, and the pipeline runs once per view at the view extent and format. With none registered nothing changes, so a desktop game needs no edit. `Empyrean.Xr` registers one over the headset when a runtime is selected. **Requires `Arcodiant.Vulkan` 0.1.2-alpha.0.41**, which adds `Swapchain.AcquireNextImage(timeoutNanoseconds, out imageIndex, semaphore, fence)`; the swapchain acquire with a timeout no longer loads `vulkan-1.dll` directly, so it is not Windows-only.
- **Added: `RenderStageScope` and `IRenderStage.Scope` (default `PerView`).** **What to update:** a custom compute or simulation stage, or any stage that builds something once per frame, should declare `RenderStageScope.PerFrame`, or under XR it runs once per eye. A `PerFrame` stage runs on view 0 only. `ComputeStage` and `ClearBufferStage<T>` take an `init` `Scope` and default to `PerFrame`; set `PerView` for a post-process over a view's scene colour. Building a pipeline now throws if a `PerFrame` stage uses an external target as an input, attachment or resolve target. **Shipped early:** `RenderStageScope`, `IRenderStage.Scope` and the `PerFrame` throw first shipped in 0.117.1 (and is in 0.118.0) without a changelog entry, so a consumer on 0.117.1 or later already has them.
- **Added: `RenderView` and `RenderStageContext.View`;** `RenderPipeline.Execute` takes an optional `view` argument (a frame with several views calls it once per view, in order, in one slot). Existing calls are one view. `RenderPipeline`'s `LastFrame*` totals now sum every view of the frame. **Shipped early:** `RenderView`, the `view` argument and the summed totals first shipped in 0.117.1 (and is in 0.118.0) without a changelog entry, so a consumer on 0.117.1 or later already has them.
- **Added: `ViewTrackedCamera`, `IViewEyeProvider`, `ViewEye` and `RenderView.Eye`.** On a Mode3D `Camera`, `ViewTrackedCamera` makes the camera draw once per view from that view's eye, with the eye's view and off-centre projection over the whole view target; with no `IViewEyeProvider` registered it does nothing. `SceneCameras.Drawn` takes an optional `RenderView view`: a custom stage that follows the scene's cameras in a multi-view frame passes `context.View`. While the views are active the camera's own `Camera.ProjectionMatrix` holds the head's projection (the widest half-angle of the eyes in each direction, between its `PerspectiveProjection` near and far), so `ScreenPointToRay` and `WorldToScreenPoint` answer for the head's frustum; each eye draws with its own. `ILodSelection.SelectedLevel` reports view 0 for a camera that renders several views. Temporal history (motion vectors, both denoisers, LOD hysteresis, portal visibility) is kept per camera and view; a multi-view frame allocates one history image per view in each denoiser. The desktop is unchanged.
- **Added: `CameraProjections.PerspectiveOffCenter(angleLeft, angleRight, angleUp, angleDown, near, far)`:** an off-centre perspective matrix from four signed half-angles (OpenXR `XrFovf` signs), for `Camera.ProjectionMatrix`; `far` may be `float.PositiveInfinity`.
- **Added: `GraphicsOptions.DisabledViewerEffects` and `ViewerEffects`** (`None`, `DepthOfField`, `Bloom`, `All`) to switch off bloom and depth of field, for XR. `null` (default) leaves the desktop unchanged; any explicit value, including `None`, wins over a host default. It is read when the stages initialise.
- **Added: the desktop mirror.** With view targets the window shows the left eye (aspect-fit, black bars, no second scene render) under the existing present mode. `ISwapchainManager.TryAcquireNextImage` is a non-blocking acquire with a timeout (a default member; other implementations compile unchanged and block), and `IFrameStateManager.BeginViewFrame` begins a view-target frame with an optional polled acquire; its default implementation throws `NotSupportedException`, so a custom `IFrameStateManager` used with an `IViewTargetProvider` must implement it. A frame with no image ready skips the mirror and never the views; `EngineMetrics.MirrorFramesSkipped` (`engine.mirror_frames_skipped`) counts those frames. **Known limit:** under Fifo the mirror holds the XR frame to the monitor's rate (60 fps on a 60 Hz monitor); turn the mirror off, or use a faster monitor, until it is decoupled. Virtual-surface images gain `TransferDestination` usage.
- **Changed: on an sRGB output the built-in tonemap no longer encodes.** **What to update:** a game's own final composite must write linear colour onto an sRGB view target; a `CompositeStage` shader that encodes, or `PixelViewPresentStage` with `InputIsDisplayEncoded`, double-encodes there. Added `TextureFormat.Bgra8Srgb` (a `switch` over `TextureFormat` with no default gains a case).
- **Changed: under XR the directional shadow cascades are one fit to the union of every eye's frustum slice,** so neither eye's outer edge falls outside every cascade. With `PerspectiveProjection.FarZ` and `ShadowOptions.MaxDistance` both unlimited the directional light keeps casting with no cascade, as on the desktop. No API change; the desktop's cascades are byte-identical.

### Arcodiant.Empyrean.Hosting.Glfw

- **Changed: `UseGlfwHost` and `UseStandardHost` throw when `UseXrHost` was called on the same builder** (either order). Pick one host entry.

### Arcodiant.Empyrean.Xr

- **Added: stereo rendering into the headset.** With a runtime selected, `AddEmpyreanXr` registers the view targets over `IXrRuntime`, and the render pipeline draws the scene once per eye into the runtime's swapchain images and submits the frame. `ShouldRender` is now honoured: with it false no frame is begun. With `None` nothing changes. See the `Empyrean.Graphics` changelog for the pipeline side (`RenderStageScope`).
- **Added: the head-tracked rig.** `XrOrigin` and `XrCamera` components and `IXrRigService` (`HeadPose`, `Tracking`, `PositionValid`, `OrientationValid`; `XrTrackingFlags`). Mark an origin entity and parent a `Camera` with `XrCamera` under it: each frame the engine writes the head pose at the predicted display time into the camera's local transform, and moving the origin moves the tracked space. Add `Camera` before `XrCamera`. **With `Runtime = None` no XR service is registered:** a system that injects `IXrSession` or `IXrRigService` does not resolve on the desktop, so ask for it with `GetService`. `AddEmpyreanXr()` called directly with `Runtime = None` leaves the desktop's service order as it is: the lighting service is not moved after the world transforms.
- **Added: `XrOptions.ReferenceSpace`** (`Empyrean:Xr:ReferenceSpace`, `XrReferenceSpace.Local` by default; `Stage` falls back to `Local` with a warning on a runtime with no stage), `IXrRuntime.ReferenceSpace`, and `IXrSession.ReferenceSpaceChanging` with `XrReferenceSpaceChange`: the runtime is about to move the space, so re-anchor. The engine has no recentre call. Not exercised on a real runtime.
- **Added: `IXrSession`:** the session `State`, `IsVisible`/`IsFocused`, a `StateChanged` event, `RequestExit()`, and an `Ended` event with an `XrSessionEndReason`. **Added `XrOptions.StopLoopOnSessionEnd`** (default true): the game loop stops when the session ends or the headset is lost, including when the runtime never sends Exiting.
- **Added: `XrOptions.Mirror`** (`Empyrean:Xr:Mirror`, default `true`), read by `UseXrHost`. **Known limit:** the mirror holds the XR frame to the monitor's rate under Fifo; set it `false` for full headset rate on a slow monitor.
- **Changed: losing the XR runtime ends the session instead of crashing.** Killing the runtime service ends the session with `InstanceLost` (or `LossPending` if only the session went) and stops the loop cleanly; `IXrSession.Ended` fires once, and can now fire from the end of a frame as well as the start. A loss wins over a requested exit: when the runtime announces a loss by event after `RequestExit`, `Ended` reports `LossPending` or `InstanceLost`, not `ExitRequested`.
- **Changed for custom backends: `IXrRuntime`** gains `IsLost` (default `false`; report a loss through it, with `SessionState` at `LossPending`, rather than throwing from a frame call), `ReferenceSpace`, `ViewTracking` and `TryTakeReferenceSpaceChange`, which a custom backend must implement.
- **Added to the synthetic runtime:** `SyntheticXrOptions.StandingHeight` (1.6 m: the default head stands there in Stage), `SyntheticXrOptions.HasStage`, `ISyntheticXrRuntime.SetViewTracking`, `ScriptReferenceSpaceChange`, and `ScriptRuntimeLoss(XrFrameCall, instance)` with `SyntheticXrOptions.LoseRuntimeAtFrame` (`Empyrean:Xr:Synthetic:LoseRuntimeAtFrame`) to test a game against a killed runtime. A custom `ISyntheticXrRuntime` must implement the new members.
- **Known limit:** the window title cannot be set after creation (the window abstraction has no setter), so show session state in an overlay.

### Arcodiant.Empyrean.Xr.OpenXr

- **Added: `UseXrHost(graphics, xr)`,** a replacement for `UseStandardHost` that runs one composition root on the desktop or in a headset from `Empyrean:Xr:Runtime` and `Empyrean:Xr:Mirror`. With `None` it registers exactly what `UseStandardHost` does. `OpenXr` with the mirror on composes the windowed core; with it off, or with `Synthetic`, the headless core on the virtual surface. Every XR branch turns depth of field and bloom off unless you set `GraphicsOptions.DisabledViewerEffects`. **What to update:** replace `UseStandardHost` with `UseXrHost`; it refuses to share a builder with `UseGlfwHost` or `UseStandardHost`. The package now depends on `Arcodiant.Empyrean.Hosting.Glfw`.
- **Added: the desktop mirror.** With the mirror on, the window shows the left eye. **Known limit:** it holds the XR frame to the monitor's rate under Fifo (60 fps on a 60 Hz monitor); turn it off, or use a faster monitor, for full headset rate.
- **Changed: the runtime creates the configured reference space** (`Empyrean:Xr:ReferenceSpace`, `Local` by default) instead of always LOCAL, logs a fallback when there is no stage, and raises `IXrSession.ReferenceSpaceChanging` when the runtime announces a change.
- **Changed: `XR_ERROR_INSTANCE_LOST` and `XR_ERROR_SESSION_LOST` from any frame call are reported through `IXrSession.Ended`** and stop the loop, instead of an unhandled error. A session-state event after an instance-loss event does not hide the loss: the session ends as `InstanceLost`. With `StopLoopOnSessionEnd = false` the backend never begins the session again after it ended (a requested exit, Exiting or an instance loss).
- **Known limit:** the Oculus runtime's `VUID-vkQueueSubmit-pCommandBuffers-00071` validation errors are the runtime's own (confirmed on one run); the engine's `XrSmoke` tool filters them, a game's own validation run still sees them.

## 0.118.1

### Arcodiant.Empyrean.Graphics

- **Added: `StandardHdrOptions` on the five ray-traced presets.** `StandardHdrRayTracedShadows`, `...Reflections`, `...GlobalIllumination`, `...GlobalIlluminationDenoised` and `...GlobalIlluminationDdgi` gain a `(builder, context, StandardHdrOptions)` overload with every option, passed down each fallback rung. The options-free overloads compose as before. A cref or `GetMethod` that names one of these presets without a signature now needs one. `DepthOfField.Mask` now works on a traced preset composed with `Mask = true`, and warns once without it, as on a raster preset. A traced `Normal` is the colour pass's, and is not the `scene.normal` the traces read.
- **Added: `StandardHdrOptions.SampledTextures`.** Pipeline render targets a game stage writes earlier in the frame, that world and view-layer materials sample (a cockpit screen). The raster `StandardHdr*` presets declare each as `SampledInput` on their world pass (both halves when split) and view-layer pass, which clears the undeclared-sampled-target error. Add the writer stage before calling the preset; the option adds no resolve and does not order stages. With shadow stages composed, the target also reaches its read layout ahead of them, so a cutout caster can sample it. Options without it compose as before.
- **Added: `StandardHdrOptions.AfterBloom`.** One or more stages, `IReadOnlyList<Func<StandardHdrTargets, IRenderStage>>`, run in list order between bloom and the tonemap or `FinalStage` on the linear HDR scene colour; `StandardHdrTargets.Hdr` is the single-sampled presented colour. `null` or empty composes nothing and the frame is byte-identical. If you kept a `FinalStage` only to run an HDR effect before a copied tonemap, move the effect here and drop the `FinalStage`.
- **Added: `acesTonemap` in the Slang module.** The presets' tonemap curve, the Narkowicz ACES fit, next to `linearToSrgb`. A `FinalStage` that copied the curve can call `linearToSrgb(acesTonemap(hdr))` and match the default final stage to the byte. Recompile against the new `empyrean.slang-module`, with `-warnings-disable 39001`: `import empyrean;` in a composite overlaps the module's `lighting` uniform buffer at set 0, binding 0. That is harmless only for functions that read no binding, as `acesTonemap` and `linearToSrgb` do. Calling a function that reads `lighting` from a composite aliases it with the composite's input.

## 0.118.0

### Arcodiant.Empyrean

- **Added: `UserPathResolution` and `UserPathSet`.** Find the per-user folders before the host is built: `UserPathResolution.Resolve(id, root)`, or `Resolve(configuration)`, which reads `Empyrean:Game:Id` and `Empyrean:Game:UserPathsRoot` and throws `ArgumentException` naming the key for an id that isn't a single folder name. Both return the folders `IUserPaths` will use and create nothing. **Gotcha:** `Resolve(configuration)` cannot see an `Id` set in code with `Configure<GameOptions>`. **Consumer action:** code that guesses at the per-user root before `Build()` can drop the guess.
- **Changed: a blank `Empyrean:Game:UserPathsRoot` now means unset.** It used to fail startup validation; it now gives the per-OS folders. **Consumer action:** none, unless you relied on that failure.
- **Changed: `mods.md` no longer says mods are never code.** Content sources still never load assemblies, but a game can now opt in to code mods with `UseCodeMods()` (`Arcodiant.Empyrean.Hosting`); they run with full trust and the opt-in is the game's acknowledgement. Mods are still found by folder name, with no manifest. **Consumer action:** none, unless you want code mods; see that package's `code-mods.md`.

### Arcodiant.Empyrean.Hosting

- **New guide: `code-mods.md`**. Writing a code mod end to end: opting in, where mods live, a worked `ICodeMod`, ordering against the game's own registrations, what a mod may replace, carrying content, versions, and every failure message. A mod's `ConfigureAppConfiguration` sees the game's configuration only, because the configuration is rebuilt once after all mods; read mod configuration in `ConfigureServices` or later. No API change.
- **Engine assemblies carry major.minor.patch**. Every shippable `Empyrean.*` assembly now has `AssemblyVersion` `{major}.{minor}.{patch}.0` (it was `0.0.0.0` at major 0), so a code mod built against a newer engine release, a later patch included, is refused before its entry is created. `FileVersion`, `InformationalVersion` and the package version are unchanged.
- **Code mods**. `EmpyreanHostBuilder.UseCodeMods()` opts a game in to loading
  `<IUserPaths.Data>/mods/<name>/<name>.dll` during `Build()`, each in its own load context that shares
  with the host, by simple name, every assembly the default context has loaded or the game's trusted
  assembly list holds. A mod is one public, non-abstract
  `ICodeMod`: `ConfigureAppConfiguration` runs after the game's and beats the command line,
  `ConfigureServices` runs before the game's, so a mod's substitute beats the engine's and a game
  registration made through a first-wins helper (`AddManager`, `AddService`, `AddSystem`); a game's plain
  `AddSingleton` appends after the mod and silently wins. `CodeModContext` gives a hook the mod's `Name`, `Directory` and the `HostBuilderContext`;
  `CodeModLoadException` names the failing mod in `ModName`. `Empyrean:Mods:Enabled=false` turns mods off
  for a launch. A game that does not call `UseCodeMods()` is unchanged. Opting in grants mods full trust.
- **Code-mod failures stop the launch**. A mod that fails while loading throws
  `CodeModLoadException` from `Build()`, naming the mod and what to do: not a valid assembly, an
  unresolved dependency, not exactly one entry type (the found types are listed), no public parameterless
  constructor, or a constructor or hook that throws. A mod whose entry references a shared assembly at a
  higher version than the host has is refused before its entry is created; a missing type or member reached
  while creating the entry or in a hook reports an incompatible engine, and one reached later is a raw
  exception. With mods on, a user folder that moved after discovery fails at startup naming both folders,
  even with no mods installed. If you use `UseCodeMods()`, set `Empyrean:Game:Id` in configuration, not in code.

### Arcodiant.Empyrean.Input

- **A blank `Empyrean:Game:UserPathsRoot` no longer hides a legacy `input.json`**. Blank means unset, and `AddEmpyreanCore` now accepts it, so with a blank root an `InputPersistenceOptions.GameId` that differs from `Id` still reads and writes the sibling folder. Nothing to change.

## 0.117.0

### Arcodiant.Empyrean

- **Added: `IFrameTiming`, `IFrameClock` and `AddFrameClock<TClock>()`.** Inject `IFrameTiming` to read the frame's `FrameIndex`, `PredictedDisplayTime`, `DisplayPeriod` and `ShouldRender`, published before the first service's `Update` and stable for the frame (`ShouldRender` is published only; nothing skips rendering on it yet). `IFrameClock`, `IFrameTimingWriter` and `services.AddFrameClock<TClock>()` replace the loop's frame clock; it wins before or after `AddEmpyreanCore()`, and a replacement clock owns the end-of-frame wait, so `PaceToFixedStep` and `MaxFrameRate` stop applying. `IFramePacer.WaitForNextFrame(period)` is for a clock that falls back to plain pacing. **Consumer action:** none; desktop behaviour is unchanged. Allocation audit: no per-frame allocation, two extra interface calls a frame (a zero-allocation test covers it).
- **Added: two XR packages, `Arcodiant.Empyrean.Xr` and `Arcodiant.Empyrean.Xr.OpenXr`.** For a VR game call `services.AddEmpyreanXr()` and set `Empyrean:Xr:Runtime` (`None` by default, `OpenXr` or `Synthetic`); for `OpenXr` also call `services.AddEmpyreanXrOpenXr()`. The core is unchanged by them apart from `IFrameTiming` above. See each package's changelog and guide. **Gotcha:** register a custom `AddFrameClock<T>()` before `AddEmpyreanXr()`; the XR package occupies the single frame-clock slot, so a game clock registered after it is dropped, even with `Runtime = None`.

### Arcodiant.Empyrean.Graphics

- **Added: `IPhysicalDevicePreference` and `IVulkanDeviceManager.QueueFamilyIndex`.** A backend registers an `IPhysicalDevicePreference` to force the GPU after the Vulkan instance exists. It may be registered more than once: every one is consulted once, a `null` answer does not count, one non-null answer forces that device, and two or more fail startup naming each preference and its device. `IVulkanDeviceManager.QueueFamilyIndex` publishes the bound queue family (always 0).
- **Added: `IVulkanRequirements.ContributeVulkan12Features`.** A backend can request Vulkan 1.2 device features; a requested feature the device does not report fails startup naming the feature and the requirement.
- **Changed: `Arcodiant.Vulkan` bumped to 0.1.2-alpha.0.40.** The new public `Image.FromHandle` adopt is available to backends for wrapping runtime-owned images as render-graph external targets. An adopted image is non-owning; never `Destroy()` it.

### Arcodiant.Empyrean.Xr

- **Added: new package `Arcodiant.Empyrean.Xr`.** XR support behind one runtime seam. `services.AddEmpyreanXr()` binds `Empyrean:Xr:Runtime` (`None` by default | `OpenXr` | `Synthetic`). With a runtime selected, an XR frame clock drives `IFrameTiming` from the headset: the predicted display time on the engine timeline, the display period, and `ShouldRender` only while the session is displayed. XR frames run from the Ready state on (with no layers until the session is displayed), so an OpenXR runtime can move the session on to Synchronized. It falls back to the engine pacer when the session is not displayed or the runtime does not throttle. `IXrFrameState` carries the raw XR display time and the session state. With `None` nothing changes. `IXrRuntime` and `AddXrRuntime<T>()` are the backend seam, not game API. Selecting `OpenXr` without `AddEmpyreanXrOpenXr()` fails at startup naming the call. Allocation audit: nothing per frame (a zero-allocation test covers it). **Gotcha:** register a custom `AddFrameClock<T>()` before `AddEmpyreanXr()`; one registered after it is ignored.
- **Added: the synthetic XR runtime.** `Empyrean:Xr:Runtime = Synthetic` runs the whole XR frame path with no headset or OpenXR runtime. It renders per-eye offscreen images on the engine's Vulkan device (default 1344x1600, `R8G8B8A8_SRGB`, 3 per eye, 45 degree FOV, 0.063 m IPD; `Empyrean:Xr:Synthetic:*`), with display time a function of the frame count alone (`n x TimeOptions.FrameDeltaTime`, else `n x DisplayPeriod`), never the wall clock. `ISyntheticXrRuntime` scripts the head pose (a fixed pose or a per-frame function) and the session state. Like OpenXR's, the synthetic session begins on Ready.

### Arcodiant.Empyrean.Xr.OpenXr

- **Added: new package `Arcodiant.Empyrean.Xr.OpenXr`.** The OpenXR backend for `Arcodiant.Empyrean.Xr`. Call `services.AddEmpyreanXrOpenXr()` alongside `services.AddEmpyreanXr()` and set `Empyrean:Xr:Runtime=OpenXr`. The engine's Vulkan startup then creates the XR instance and head-mounted-display system, enables the runtime's `XR_KHR_vulkan_enable` instance and device extensions, and uses the GPU the runtime drives. Startup fails with a message naming the `XrResult` when no runtime is active or no headset is connected. The Khronos OpenXR loader 1.1.65 ships in the package (`runtimes/win-x64/native`, Apache-2.0) and is always the one loaded; the consuming project needs a `win-x64` RuntimeIdentifier. Registers an `IPhysicalDevicePreference` that answers `null` unless the runtime is OpenXr. No OpenXR type is public.
- **Added: the OpenXR session.** With `Empyrean:Xr:Runtime=OpenXr`, startup creates an OpenXR session on the engine's Vulkan device and queue family, a LOCAL reference space, and one swapchain per eye at the runtime's recommended size. The format is `R8G8B8A8_SRGB` when offered, else `B8G8R8A8_SRGB`; a runtime offering neither fails startup with an error naming its list. The XR frame clock drives `xrWaitFrame`/`xrBeginFrame`/`xrEndFrame`, begins and ends the session when the runtime asks, and submits one projection layer per frame from the views it is given. The session and XR instance are destroyed before the Vulkan device at shutdown. With the runtime selected, the backend also enables `timelineSemaphore` and `shaderStorageImageMultisample` on the engine's device, which the runtime uses. Allocation audit: the frame calls allocate nothing (native structs and `stackalloc`); this was not measured on a headset. **Known:** under the Oculus runtime with Vulkan validation on, `VUID-vkQueueSubmit-pCommandBuffers-00071` errors from the runtime's own submissions remain.

## 0.116.0

### Arcodiant.Empyrean.Graphics

- **Added: particles in ray-traced reflections.** On `StandardHdrRayTracedReflections` and on every ray-traced GI, GI-denoised and DDGI preset (they compose the reflection stage), an `Additive` or `Weighted` emitter now shows in traced mirrors at its mirrored position, with the colour it has seen directly times the mirror's tint, hidden by opaque geometry in front of it, including an emitter behind the camera. `DepthFadeDistance` is measured against the reflected surface and the camera fade does not apply. A `Weighted` particle is premultiplied over (it adds its colour and dims what lies behind it along the ray, without sorting), and a particle with `ReceivesFog` is fogged at its distance along the reflected ray. Mechanism: each frame an opted-in emitter's particles are gathered on the GPU into an AABB and record buffer, and one procedural instance is added after every other top-level record, on the new engine-owned ray-mask bit `0x10` (Particle) with shader-binding-table record offset 1; a particle disc is traced after the opaque hit. A frame with no opted-in emitter is unchanged. **Consumer action:** emitters on those presets now appear in mirrors and pay the cost, so nothing needs to change to get the feature; set `ParticleEmitter.IncludeInReflections = false` (the default is `true`) on an emitter that should stay out of mirrors. The cost, in a Debug build with validation on, an RTX 5070 Ti at 1920x1080, median: about 0.04 ms at 1 000 particles, 0.2 ms at 10 000 and 2.4 ms at 100 000 for the reflection stage, plus a gather and BLAS build of 0.1 to 0.3 ms; zero with no opted-in emitter. The traced-shadows and raster presets never gather and pay nothing. Not reflected yet: `Cutout` and array-textured emitters (logged once, event 2165). Only emitters are gathered: a hand-built `ParticleRenderable` (lit or not) and particle fields are never gathered, and neither is logged. Also, a tracing stage of your own must not ask for `0xFF`; ask for the bits it means (`0x02` for what is there, `0x01` for occluders). A custom ray-tracing pipeline built on `ray_reflection.slang` needs the any-hit stage visible on set 0 bindings 0 and 4.
- **Added: procedural hit groups in ray-tracing pipelines.** `HitGroupDescription.IntersectionShaderSpirv` makes a hit group procedural: it intersects AABB geometry, with optional closest-hit and any-hit shaders beside it, and shares the pipeline-wide `EntryPoint`. A group without it is a triangle group, exactly as before. `RayTracingPipelineDescription.HitGroups` now documents the table contract: group *i* is shader-binding-table hit record *i*. Game `ProceduralInstance`s still always get record offset 0. **Consumer action:** none for existing pipelines.
- **Added: `sampleTexture2DLevel(slot, uv, lod)` in the shared Slang module.** An explicit-level bindless 2D sample for ray-tracing stages, where there are no derivatives. See `docs/slang-module/ray-hits.md`. **Consumer action:** none.

## 0.115.3

### Arcodiant.Empyrean.Graphics

- **New: multi-dispatch `ComputeStage` and `RenderStageContext.Barrier`**. A new
  `ComputeStage` constructor takes `Func<int> dispatchCount` (read once per frame at record time; 0 is
  valid) and `Func<int, uint> pushValue` (dispatch index to a `uint` pushed at offset 0 before each
  dispatch, so the description needs a `PushConstantRange` for `ShaderStageFlags.Compute` covering a
  `uint`). The workgroup count stays fixed at construction and is shared by every dispatch; a new count
  means `Rebuild()`. Between consecutive dispatches the stage barriers every buffer it declared
  `ComputeWrite` or `ComputeReadWrite`, one `vkCmdPipelineBarrier` per buffer per step. A hand-written
  `IRenderStage` gets the same ordering from the new `RenderStageContext.Barrier(StorageBuffer,
  BufferAccess)`, which goes through the pipeline's buffer sync so later stages and the next frame still
  barrier against it. **To record many dispatches, replace a hand-rolled stage or a one-dispatch-per-frame
  workaround with the new overload; delete raw `PipelineBarrier` calls between dispatches.** Two stages
  that both declare `ComputeReadWrite` on one buffer already got a compute-to-compute barrier; the
  `BufferAccess` doc now says so. `Barrier` is for compute and transfer stages only: called from a
  stage with attachments (inside a render pass) it throws `InvalidOperationException`. A null
  `dispatchCount` or `pushValue` throws `ArgumentNullException`. Allocation audit: the multi-dispatch
  path allocates nothing per frame (a struct `List` enumerator, a `stackalloc` push constant and an
  interface call on the pipeline; the stage's write-buffer list is built once at `DeclareIO`).
- **New: `IStorageBufferReadback`** reads a `StorageBuffer<T>` back to the CPU after
  the frame that wrote it: `ReadAsync(buffer)` for the whole buffer, `ReadAsync(buffer, elementOffset,
  elementCount)` for a range, each a `Task<T[]>`. The copy is recorded after the pipeline's last
  stage, so it sees every stage's writes. On a headless host a read requested before
  `IOffscreenRenderer.RenderFrame()` has completed when it returns; on the windowed host it completes
  `FramesInFlight` frames later. Registered by `AddEmpyreanGraphicsCore` and
  `AddEmpyreanGraphicsHeadlessCore`. **To read a buffer, create it with
  `additionalFlags: BufferUsageFlags.TransferSource`**; a read of one without it throws
  `ArgumentException`, and one already passed to `Destroy` throws `ObjectDisposedException` at the
  call (a read queued before `Destroy` faults its task the same way). A buffer no stage used this frame is still readable (it holds what the last
  writer left). Each read allocates a staging buffer and the result array: not a zero-allocation
  per-frame path.
- **New: `BufferAccess.TransferSource`**: declare it for a buffer a stage copies *from*
  (`vkCmdCopyBuffer`), and the pipeline barriers the copy after the buffer's last write and the next
  write after the copy. If you hand-wrote that barrier, drop it and declare the access.
- **New: `StorageBuffer.Usage`** reports the Vulkan usage the buffer was created with.

## 0.115.2

### Arcodiant.Empyrean.Input

- **Added: binding presets.** `services.ConfigureInputPreset(InputPresets.FpsWasd)` loads one of six shipped keyboard-and-mouse binding sets — `FpsWasd`, `TwinStick`, `TopDown2d`, `PlatformerSide`, `ThirdPerson3d`, `MenuOnly` — as default bindings, ahead of `input/bindings.json`, which adds to it. Ids share one scheme (`movement.forward`, `combat.primary`, `menu.pause`, …), gameplay bindings are in mode `gameplay`, and everything joins the `IInputRebinder` roster with display names; saved overrides diff against the preset. New public API: `InputPresets` (the content paths, plus `All`), `IInputPresetLoader.LoadPreset(string)` (a lifecycle type — call it from the `Initialise` of a type that injects it), `ConfigureInputPreset`, and `InputPersistenceOptions.Presets`. The presets are embedded content at `input/presets/<name>.json`, which your own content shadows. **Changed:** a second bindings file loaded through `IBindingTableLoader` now joins a mode an earlier file declared instead of registering a duplicate of it, and throws `InvalidOperationException` when it declares an action or axis id an earlier file already did, or a shared mode with a different `textInputAllowed`. **What to update:** nothing for an existing game; a new one can replace a hand-written `bindings.json` with a preset and keep only its additions.

## 0.115.1

### Arcodiant.Empyrean

- **Added: a frame-rate cap — `TimeOptions.MaxFrameRate` / `ITimeService.MaxFrameRate`.**
  `Empyrean:Time:MaxFrameRate` (fps, unset by default = uncapped) makes the loop sleep out the rest of
  each frame, with the same timer-resolution-raised sleep-then-spin mechanism as `PaceToFixedStep`.
  Set or clear it at run time through `ITimeService.MaxFrameRate` (e.g. from a settings menu); the loop
  applies it from the end of that frame. It caps render frames for any host, unlike `PaceToFixedStep`
  (windowless, paced to the fixed step); with both set the later deadline wins. Ignored with one warning
  under `FrameDeltaTime`. Values that are not positive and finite fail startup validation, or throw from
  the setter. **Consumer action:** none; additive. An `ITimeService` test double needs no change — the
  interface supplies `MaxFrameRate` (reads `null`, refuses a set). A game that **replaces** the engine's
  `ITimeService` must implement `MaxFrameRate` itself, or the cap never applies and setting it throws.

## 0.114.4

### Arcodiant.Empyrean

- **Added: `SpriteTilt`.** A component beside `Transform2D` that tilts a Mode2D sprite in perspective: `Angles` (radians about the sprite's own X and Y axes, X first) and `PerspectiveDistance` (world units, like CSS `perspective`; 0 = no foreshortening). `LocalMatrix(scale, localMin, localMax)` is the projective matrix the renderer pre-multiplies onto the world matrix (order `Scale → Tilt → Rotation → Position → parent`), with the distance raised as needed to keep every corner's divisor at `SpriteTilt.MinW` (0.1). It never touches `WorldTransform`, so children, ordering and Y-sort see the untilted sprite. Decodes from scene JSON as `"SpriteTilt": { "Angles": { "X": 0.35, "Y": 0 }, "PerspectiveDistance": 800 }`. Drawing it needs the Graphics package; see its `2d-sprites.md`. **Consumer action:** none; additive.

### Arcodiant.Empyrean.Graphics

- **Added: perspective tilt for Mode2D sprites.** A Mode2D `MeshInstance` whose entity carries a `SpriteTilt` is drawn rotated about its own X and Y axes and foreshortened, perspective-correct for its texture, atlas cell, tint and every material (opaque, alpha-tested, blended, fragment variant), in its usual `ZIndex` / Y-sort order and never near/far clipped. Applied to the draw copy after pixel snapping (snap the untilted placement, then tilt) and before the Y-sort depth; Mode3D, shadows and ray tracing ignore it. New `MeshInstance.TiltedWorld(world, tilt, scale)` returns the matrix a tilted sprite is drawn with — a mesh-local point draws at `Vector4.Transform(new(x, y, 0, 1), m)` divided by its `W` — and `MeshInstance.GetWorldBounds` now projects and divides the corners for a matrix with a non-zero w column, so `GetWorldBounds(TiltedWorld(...))` contains the drawn sprite (an affine matrix gives the same bounds as before). A fragment variant's `worldPos` on a tilted sprite is the tilted point before the perspective divide; untilted draws are byte-identical to before. **Consumer action:** none; to hit-test a tilted card, use `TiltedWorld` (see `recipes/2d-sprites.md#perspective-tilt`).

## 0.114.3

### Arcodiant.Empyrean.Graphics

- **Fixed: single-attachment engine draws no longer log `Undefined-Value-ShaderOutputNotConsumed`.** The immediate overlay's text and primitives, and a `SceneRenderStage` with neither a mask
  nor a normal output, now draw with a colour-only build of the standard fragment shader, which declares
  no location-1 output. The per-draw validation warning is gone, for example in a UI-only window. Each
  such pipeline still logs a one-time `WARNING-Shader-OutputNotConsumed` **performance** hint at
  creation, for the vertex stage's unread mask varying. `EngineContent.StandardFragmentShader` is
  unchanged: a pipeline you build from it with one colour attachment still declares the mask output.
  Nothing to change.

## 0.114.1

### Arcodiant.Empyrean.Graphics

- **Changed: the engine now picks the best GPU instead of the first one enumerated.** On a
  machine with more than one GPU — typically a laptop with integrated and dedicated graphics — the
  device is chosen by suitability first (Vulkan 1.3, the required extensions and descriptor-indexing
  features, a graphics + compute queue), then a discrete GPU over an integrated one, then the most
  device-local memory. Previously device 0 was always used, which was often the integrated GPU. The
  startup log lists every device with the reason any was skipped, and names the one selected. If no
  device is suitable, startup throws naming each device and why, rather than failing later in device
  creation. Nothing to change on a single-GPU machine.
- **New: `GraphicsOptions.DeviceName` (`Empyrean:Graphics:DeviceName`).** Pins the GPU by a
  case-insensitive substring of its name, e.g. `"Radeon"` or `"Intel"`; a name matching no suitable
  device logs a warning and falls back to the automatic choice.

## 0.114.0

### Arcodiant.Empyrean

- **A game's own root can run with no window: `UseStandardHost()` and the virtual surface.**
  `Arcodiant.Empyrean.Hosting.Glfw` adds `UseStandardHost()`, now the default composition root
  (`EmpyreanHostBuilder.CreateDefault(args).UseStandardHost()`): windowed, or, with
  `Empyrean:Graphics:VirtualSurface=true` from the command line, environment or `appsettings.json`, the
  same root on the virtual presentation surface with windowless input. `testing.md` *Running without a
  window* now covers the switch and when to prefer it over `IOffscreenRenderer`; the package directory in
  `AGENTS.md` names `UseStandardHost()` as the entry. To adopt it, replace `UseGlfwHost()` with
  `UseStandardHost()`; nothing else changes while the switch is off.
- **`testing.md` *Running without a window*: the immediate overlay and retained UI draw headless.**
  The headless host no longer lacks `ITextRenderer` / `IScreenPrimitives`; HUD, dialogue and menu golden
  images render into bound targets with no window. The section says which surfaces work and which input
  wire-up `AddEmpyreanUi()` needs there.

### Arcodiant.Empyrean.Graphics

- **Screenshots and a run-time resize on the virtual surface.** With
  `GraphicsOptions.VirtualSurface` on, `IScreenshotService` captures work as windowed (`Capture`,
  `CaptureAsync(path)`, `CaptureAsync(CaptureOptions)` with both capture points and a `MaxWidth` downscale), a
  `PerspectiveProjection` camera takes the virtual window's aspect, and new `IVirtualWindow.Resize(width,
  height)` changes the extent at run time (arguments must be greater than zero), raises `Resized` once and
  recreates the virtual swapchain on the next frame. A capture queued before the resize completes at the old
  size. Adding a member to `IVirtualWindow` is source-breaking only for a game that implements it, which the
  engine does not expect.
- **A headless host can render its swapchain composition every loop iteration.** New
  `GraphicsOptions.VirtualSurface` (default `false`, bound from `Empyrean:Graphics:VirtualSurface`) and a new
  overload `AddEmpyreanGraphicsHeadlessCore(Action<GraphicsOptions> configure)`, which reads the option when
  the core is registered. With it on, the headless core registers a virtual window (new public
  `IVirtualWindow : IWindow`, the primary and only `IWindowService` window, sized `WindowWidth` ×
  `WindowHeight`), a virtual swapchain (`R8G8B8A8_UNORM`, one image per frame in flight) and the windowed
  core's loop rendering: the render pipeline system, camera projection and controllers, `IPixelView` and
  `IScreenshotService`. `IGameLoop.Run()` then draws one frame per iteration, `StandardHdr*` presets included,
  with no window and no present. On such a host `IOffscreenRenderer.RenderFrame()` throws, pointing at
  `IScreenshotService` and `IRenderTargetReadback`. **What to update:** a test that ran windowed only to
  render a `StandardHdr*` composition through the loop can use
  `AddEmpyreanGraphicsHeadlessCore(o => o.VirtualSurface = true)`. Setting the key in configuration alone
  does not switch the parameterless overload. With the option off, the headless core is unchanged.
- **The immediate overlay draws on a headless host.** `AddEmpyreanGraphicsHeadlessCore()`
  now registers what `AddEmpyreanGraphicsCore()` does for the overlay: `IScreenPrimitives`, `ITextRenderer`,
  the built-in `IFont`, `IImmediateSurfaceFactory` and `IImmediateSurfaceRegistry`. A headless
  composition's `context.DefaultImmediateRenderers` holds the DI pair and `context.CreateImmediateSurface()`
  works, so `AddImmediate` into a `DeclareRenderTarget` target draws rects, sprites and text that
  `IRenderTargetReadback` reads back, matching a windowed host's to within 1. **What to update:** a HUD or
  menu capture test that ran windowed only for the overlay can move to the headless host; draw on a tagged
  surface (or the default pair) into a bound target, and render one frame before the first submit to a
  tagged surface, since the headless host composes on its first `RenderFrame()`. The overlay drawn to the
  swapchain still throws, naming the headless host. Composing both cores registers the overlay once.

### Arcodiant.Empyrean.Hosting.Glfw

- **New: `UseStandardHost(Action<GraphicsOptions>? configure = null)`, the default host entry.** With `Empyrean:Graphics:VirtualSurface` unset or `false` it registers exactly what
  `UseGlfwHost()` does. With it `true` (command line, environment variable or `appsettings.json`) it
  registers `AddEmpyreanGraphicsHeadlessCore()` on the virtual surface (no window, no GLFW, the real
  render loop and `IScreenshotService`) plus the windowless input backend, fed by the `IRawInputSource`
  you registered in `ConfigureServices` or by an empty `SyntheticInputSource`. The delegate's values are
  defaults that configuration beats, `VirtualSurface` included; a non-boolean value throws at `Build()`.
  **What to update:** replace `.UseGlfwHost(...)` with `.UseStandardHost(...)` to let one root run
  headless from configuration; keep `UseGlfwHost()` where a window is mandatory.
- **Changed: `UseGlfwHost()` and `UseStandardHost()` on one builder throw** `InvalidOperationException`,
  in either order, asking you to pick one. `UseGlfwHost()` stays strictly windowed and ignores
  `Empyrean:Graphics:VirtualSurface`.

### Arcodiant.Empyrean.Ui

- **`AddEmpyreanUi()` runs on a headless host.** With the overlay now registered by
  `AddEmpyreanGraphicsHeadlessCore()`, a UI root on a tagged surface (`IUiService.Root(sceneId, surfaceTag)`)
  draws into a bound render target and reads back as it does windowed. It resolves with
  `AddEmpyreanInputSynthetic(source)`, which registers no `IWindowService`, and with a `SyntheticInputSource`
  as `IRawInputSource` plus a no-window `IWindowService` before `AddEmpyreanInputGlfw()`. **What to update:**
  with no `IWindowService`, a root on the default surface has no window to size it, and layout now throws
  `InvalidOperationException` naming the headless host instead of failing to resolve; put headless roots on a
  tagged surface. Input routing on headless UI is not covered: set UI state in code.

## 0.113.1

### Arcodiant.Empyrean.Input

- **Added: `AddEmpyreanInputSynthetic` — input on a host with no window.** `services.AddEmpyreanInputSynthetic(source)` registers a `SyntheticInputSource` as the raw source plus the real `IInputService`, `IInputBindingService` and `IGestureDetector`, with no `IWindowService`, no `Empyrean.Input.Glfw` and no GLFW — for `AddEmpyreanGraphicsHeadlessCore()`, a bare `AddEmpyreanCore()` scenario runner or a server. `CursorMode` round-trips and `SetCursorPosition` moves `CursorPosition`, touching nothing else. No `IClipboard` or `IGamepadMappings` is registered. The overload `AddEmpyreanInputSynthetic(Func<IServiceProvider, Stream> openRecording)` is `AddInputPlayback` plus the same backend. Calling it together with `AddEmpyreanInputGlfw()` or `UseGlfwHost()`, in either order, throws `InvalidOperationException` during composition; a windowed run keeps `AddSingleton<IRawInputSource>(source)` before `AddEmpyreanInputGlfw()`. **What to update:** on a windowless host, replace the synthetic source + `AddEmpyreanInputGlfw()` composition with `AddEmpyreanInputSynthetic(source)`, then delete the test-only `IWindowService` you registered for it and the `Empyrean.Input.Glfw` package reference.

### Arcodiant.Empyrean.Input.Glfw

- **Changed: `SetCursorPosition` before the window exists is a no-op for GLFW.** It no longer calls
  `Glfw.SetCursorPos` with a null window handle; the service's cached `CursorPosition` still updates.
- **Changed: `AddEmpyreanInputGlfw()` refuses the windowless backend.** Composed together with
  `Empyrean.Input`'s new `AddEmpyreanInputSynthetic`, in either order, it throws `InvalidOperationException`.
  **What to update:** nothing for an existing game; a windowless host should drop this package for
  `AddEmpyreanInputSynthetic(source)` (see the Input changelog).

## 0.113.0

### Arcodiant.Empyrean.Animation

- **`SpriteAnimator` drives a `Mode3D` quad, and the frames show upright.** On a `Mode3D` `primitive:Quad` the animator's
  top-left `AtlasRect` shows each cell the right way up with no flip (a custom mesh follows its own UVs); with
  `LitTexturedCutout` the raster and traced shadows follow the current frame. **What to update:** write rects as-is
  and drop any game-side flip or `AtlasRect` guess; stand the sprite up with `MeshInstance.Billboard = BillboardMode.AxisY`
  (Graphics). No API change in this package.

### Arcodiant.Empyrean.Graphics

- **New: `MeshInstance.Billboard` (`BillboardMode.None` / `Screen` / `AxisY`), one orientation rule in every pass**. `AxisY` stands a quad upright and turns it to the camera's yaw, so a pixel sprite keeps its feet on
  the floor and stays parallel to the view; `Screen` is the old camera-facing behaviour. Colour, culling, depth prepass
  and the directional, point and spot shadow maps draw the same pose, and so does the ray-traced acceleration
  structure (posed by the world camera with the lowest `Order` among the active scenes). `IsBillboard` is now an alias
  for `Screen`; a scene file may use `"Billboard"` or `"IsBillboard"`, and a pair that disagrees fails to load.
  **What to update:** delete any system that writes a yaw into a sprite's `Transform3D` and set
  `Billboard = BillboardMode.AxisY`. Instanced batches still exclude billboards; there is no `FixedTilt`.
- **New: `MeshInstance.BillboardShadow = BillboardShadowMode.FaceLight`** casts the directional shadow of a billboard
  from a copy turned toward the sun, so a side-on sun gives a silhouette, not a sliver. It stands through the sprite's
  foot pivot, so the shadow starts at the feet (a `Screen` sprite's feet gap is larger). On raster presets the sprite reads
  its sun shadow at that pivot: another caster's shadow covers it all or nothing. On the traced presets a second,
  sun-only instance casts it and the sun ray skips the sprite's own caster, so other shadows land per pixel; the
  `ForceOpaque` candidate mode cannot skip it. Point and spot shadows ignore `FaceLight`, and rays other than the sun
  see the drawn pose.
- **A `LitTexturedCutout` sprite casts its silhouette from directional, point and spot lights, and the shadow follows
  the `SpriteAnimator` frame.** The shadow passes read the instance `AtlasRect`. `SpriteAnimator` works on `Mode3D`
  `primitive:Quad`s, and each frame shows upright with no flip. **What to update:** drop any blob-shadow fallback and write
  rects as-is.
- **Changed: `SamplerDescription` gains `MaxLod`, `MinLod` and `MipLodBias`**, and material files take
  `maxLod`, `minLod` and `mipLodBias` at top level, on `shaderParams` entries and per map (`{ "texture": ..., sampler keys }`).
  **What to update:** the constructor changed, so **recompile** anything built against an earlier Graphics (binary
  break; source using `with` is unaffected). A zero-initialised `default(SamplerDescription)` now has `MaxLod = 0` and
  clamps to mip 0; start from a `SamplerDescriptions` preset. `MaxLod = 0` keeps pixel art crisp.
- **Changed: traced presets agree with raster billboards, and traced hits apply `AtlasRect`.** An animated sprite's
  traced shadow, reflection and GI bounce cut out its current frame. `GeometryInfo` grows from 48 to 64 bytes
  (`AtlasRect` at offset 48) and the visibility ABI goes **4 to 5 to 6**. **What to update:**
  - Recompile every visibility variant and any shader that imports `empyrean` against the new module; the engine
    refuses a stale variant at registration.
  - A game's own ray-query stage that declares the row itself must grow its row struct to 64 bytes (`vec4 atlasRect`).
    Nothing rejects a stale one: it silently reads zeros.
  - Ask occluder mask `0x05` (drawn pose) or `0x09` (sun caster pose) instead of `0x01` to keep seeing `FaceLight`
    billboards.
  - A C# reader of `GeometryInfo` sees the 64-byte size and the new field. GI and DDGI output differs at the pixel
    level (driver codegen), not visibly.
- **New recipe** `recipes/pixel-sprites-in-3d.md` and the *Billboards* gotchas in `AGENTS.md`.

## 0.112.2

### Arcodiant.Empyrean.Diagnostics

- **Changed: the debug HUD toggle is a rebindable input action.** `DebugHudToggleService` no longer polls a raw key. It registers **`engine.debug_hud.toggle`** (new const `DebugHudOptions.ToggleActionId`, display name *Toggle debug HUD*, `Global` mode, default `F3`) through `IInputRebinder.RegisterAction`, so players can rebind it to a key, chord, gamepad button or gesture, a Controls screen lists it, binding prompts format it, rebinds are saved to `input.json`, and it no longer fires while a text field has the keyboard. **Removed: `DebugHudOptions.ToggleKey`** and the `Empyrean:DebugHud:ToggleKey` key. **Added: `DebugHudOptions.ToggleEnabled`** (`bool`, default `true`, bound from `Empyrean:DebugHud:ToggleEnabled`): `false` registers no action, so the HUD is config-only. **Requires `AddEmpyreanInput()`** (already called by `AddEmpyreanInputGlfw()`). **What to update:** `ToggleKey = null` or an empty `ToggleKey` setting becomes `ToggleEnabled = false`. Any other `ToggleKey` value becomes an `engine.debug_hud.toggle` entry in your `bindings.json` with that key (the file's definition wins over F3). Delete `ToggleKey` from settings files: a strict configuration source rejects the unknown key.

### Arcodiant.Empyrean.Input

- **Added: rebindable actions registered in code.** `IInputRebinder.RegisterAction(string id, string displayName, ActionDefinition definition)` adds an action to the rebind roster without a `bindings.json` entry: it appears in `Actions`, resolves through `TryGetAction`, and can be rebound, reset to `definition` and saved by `SaveOverrides` under `id`, with a saved override applied as it registers. Call it from the `Initialise` of a type that injects `IInputRebinder` (earlier throws `InvalidOperationException`). An `id` already in the roster returns the existing handle, so declaring an engine action's id in `bindings.json` overrides its default. The debug HUD toggle (`engine.debug_hud.toggle`) is the first engine action registered this way. **Changed:** `input.json` entries for an id nothing registered are now kept by `SaveOverrides` instead of dropped, and the warning about them is logged on the rebinder's first `Update` rather than at load. **What to update:** a hand-written `IInputRebinder` must add `RegisterAction`; expect `engine.debug_hud.toggle` in `Actions` when `AddEmpyreanDiagnostics` is registered, and filter it from a Controls screen if you don't want it shown.

## 0.112.1

### Arcodiant.Empyrean.Graphics

- **Billboards cast shadows, and write prepass depth and velocity, in their drawn pose**. A Mode3D
  `MeshInstance` with `IsBillboard` used to face the camera only in the colour pass and culling; the depth prepass
  (depth, velocity, normal, cutout) and the directional, point and spot shadow maps drew it in its authored rotation,
  so its shadow, and anything reading prepass depth or velocity (SSAO, traced shadows, TAA), disagreed with what was
  on screen. Every raster pass now uses the camera-facing pose. Shadow casters take the pose of the lighting set's world
  camera (the one the cascades are fitted to) and are drawn with no face culled, so a billboard casts whichever side
  the light sees. **What to update:** nothing to change in code; expect billboard shadows to follow the camera, and
  remove any workaround that turned a billboard's authored rotation toward a light or marked its material double-sided
  for shadows. Ray-traced passes still see the authored pose.

## 0.112.0

### Arcodiant.Empyrean.Graphics

- **Cutaway rendering: clip volumes and a dithered fade, in every raster pass**. See the
  new *Cutaway rendering* guide and the cutaway helpers reference.
  - New `ClipVolume` component (up to four planes and one oriented box in its entity's local space, `Invert`,
    `KeepShadow`, `SoftEdge`, `CapColor`) and `MeshInstance.ClipVolume`, `Fade`, `SubmeshFades` / `GetSubmeshFade` and
    `FadeKeepsShadow`. A plane removes `Dot(Normal, p) > D`, the opposite sign of `Plane.DotCoordinate`; points on a
    plane or box face are kept. At most eight volumes per scene (extras draw unclipped, log event 2133).
  - A Mode3D `MeshInstance` with a `ClipVolume` loses every fragment on the cut side, dithers out inside `SoftEdge`, and
    draws back faces seen through the cut in the volume's flat `CapColor` (culling off). An opaque instance with
    `Fade < 1` dithers in a stable screen-space 8x8 pattern and still writes depth; a blended one multiplies its alpha by
    `Fade`, keeps its own culling and shows no cap. The depth prepass drops exactly the pixels the colour pass does.
  - **Shadows.** A caster clipped by a volume whose `KeepShadow` is false casts only its remaining part; a caster with
    `Fade < 1` and `FadeKeepsShadow = false` casts about `Fade` of its shadow (an ordered dither in shadow-map texels).
    Directional, point and spot raster shadows all follow. `CastsShadow = false` still wins.
  - **Behaviour change: cutout materials now cast cut-out shadows.** A material with `AlphaCutoff` > 0 used to cast its
    solid silhouette in every raster light; it now casts a shadow with its holes. **Action:** if a scene relied on the solid
    shadow, set the part's `CastsShadow = false`. Instanced batches still cast cutouts solid.
  - **Traced presets:** the colour pass and prepass clip and dither, but traced shadows, AO, reflections and GI see the
    full, unfaded hull.
  - **Limits (v1):** instanced batches and tile layers are unclipped and unfaded, `Mode2D` is unaffected, at most four
    planes and one box per volume, one volume per instance. Planes cannot be authored in a scene file (set them from code).
  - **Fragment variants opt in.** A variant that does not is drawn unclipped in colour (the depth passes and shadows still
    clip it). **Action:** to honour a volume and `Fade`, declare `CutawayFragmentInput` as the parameter directly after
    `StandardFragmentInput` and call `applyCutaway` (see the guide). The `visibilityAbi` is unchanged and a compiled variant
    needs no recompile to keep working.
  - **Internals a custom stage may notice:** instances carry a clip slot and fade at vertex location 24
    (`StandardInstanceData` grows to 160 bytes, `MotionInstanceData` to 144), and set 2 gains the per-scene clip-volume table
    at binding 11. The Slang module exports `cutawayKeep`, `cutawayCoverage`, `cutawayKeepsShadow`, `ditherKeep` /
    `ditherKeepComplement`, `applyCutaway` and `alphaTestPasses`.

## 0.111.1

### Arcodiant.Empyrean.Graphics

- **Blocking GPU waits fail instead of hanging**. A blocking GPU wait no longer hangs forever. `IVulkanDeviceManager.SubmitAndWait` (and so every blocking upload: textures, buffers, `WithTransientCommandBuffer`) throws `GpuWaitTimeoutException` (names the operation and elapsed time) when its fence is not signalled within 60 s, and `GpuDeviceLostException` on `VK_ERROR_DEVICE_LOST`. Both are new public types; catch them only to report, since the device is in an unknown state afterwards.

## 0.111.0

### Arcodiant.Empyrean.Graphics

- **Depth of field: a stage on every `StandardHdr*` preset, with a focus range in world units**. See the new *Depth of field* guide.
  - **Breaking, to an API nothing read:** `DepthOfField` is reshaped. `FocalDepth`, `FocalRange` and `MaxBlurRadius` are
    removed. The fields are now `Enabled`, `NearFocus` / `FarFocus` and `NearTransition` / `FarTransition` in metres along
    view depth, `NearBlur`, `MaxRadius` (a fraction of the view height, clamped to 0.03), `Mask` and `MaskThreshold`
    (`DepthOfFieldMask`: `None`, `SharpAtOrAbove`, `SharpBelow`). Put it on the **world camera** (the untagged Mode3D camera
    on the primary layer); a component on any other camera is ignored. Every field is read each frame, with no rebuild. The
    sharp range does not move with the near or far plane or the `DepthConvention`.
  - **New** `DepthOfFieldStage` and `RenderPipelineBuilder.AddDepthOfField(sceneColor, sceneDepth, mask?)`: a
    full-resolution 48-tap depth-aware disc gather. The far field never takes sharper foreground; with `NearBlur`, a blurred
    foreground's edge spreads over what is behind it; pixels in focus that no near blur reaches are bit-for-bit unchanged.
    Under MSAA the circle of confusion reads each pixel's nearest depth sample. Taps above a luma of 4 are weighted down to
    avoid fireflies, which dims the bokeh of small, very bright highlights.
  - **Every `StandardHdr*` preset composes it** (raster and ray-traced, every fallback rung) on the resolved HDR scene colour,
    **before bloom** and before the tonemap or `StandardHdrOptions.FinalStage`, reading the preset's `scene.depth`. Bloom now
    blooms the blurred image, and a `FinalStage` sees colour after depth of field. A depth layer farther than the world
    camera's is treated as far; a nearer one and the view layer stay sharp.
  - **The mask** holds pixels sharp by `MeshInstance.MaskWeight` on the raster presets composed with
    `StandardHdrOptions { Mask = true }` (`SharpAtOrAbove`: `>=`, `SharpBelow`: `<`; under MSAA a pixel is held when any
    sample passes). A held pixel is not blurred and does not bleed into a neighbour's blur. `MaskWeight` is one channel, so
    split the 0..1 range with any other mask consumer. On the traced presets, or with no `Mask` option, the mask is ignored
    and one warning is logged.
  - **Absent costs nothing visible:** with no component, a disabled one or `MaxRadius` 0 the frame is byte-identical, with no
    command and no allocation. The graph records two extra image barriers per frame and the scene depth gains the `Sampled`
    usage bit; a raster pipeline that declares `Mask` records one more image barrier per frame, depth of field on or off.
  - **Cost** on an RTX 5070 Ti (driver 616.92): 0.300 ms at 1080 p with `MaxRadius` 0.01, 0.661 ms at 1440 p with 0.03,
    1x. There is no half-resolution path.
  - **What to update:** delete a home-grown depth of field in `StandardHdrOptions.FinalStage` or `Effects` and put a
    `DepthOfField` on the world camera; rename any use of the removed fields.

## 0.110.0

### Arcodiant.Empyrean.Graphics

- **Frame capture no longer stalls the frame, and can return pixels, skip the overlay and downscale on the GPU**. `IScreenshotService` used to `Device.WaitIdle()` and encode + write the PNG inside the
  frame that served the request. Now the frame records a copy; it completes on that frame slot's fence a few frames
  later, and the swizzle, PNG encode and file write run on the thread pool. See the new
  *Frame capture* guide.
  - New `IScreenshotService.CaptureAsync(CaptureOptions)` returns `Task<RenderTargetPixels>`: the frame as RGBA8,
    display-encoded (`Format` is `Rgba8Srgb`), a BGRA swapchain swizzled. New `CaptureOptions` record (`Point`,
    `MaxWidth`, `MaxHeight`, `OutputSize(width, height)`) and `CapturePoint` enum (`Presented`, `BeforeOverlay`). The new
    member is a default interface method that faults `NotSupportedException`, so an existing test double still
    compiles.
  - `CapturePoint.BeforeOverlay` returns the frame before the default immediate surface (HUD, debug text, retained UI)
    draws. New `CapturePointStage` and `RenderPipelineBuilderExtensions.AddCapturePoint(target)`;
    `RenderPipelineBuilder.ComposesCapturePoint` says whether a composition has one. Every built-in preset (`Standard`,
    `PixelView`, every `StandardHdr*` rung) composes one just before its untagged `ImmediateRenderStage`. The stage
    declares no IO and records nothing while idle; serving a request leaves the presented frame unchanged.
  - `MaxWidth` / `MaxHeight` downscale on the GPU at either point (an exact area-weighted box filter of the
    display-encoded bytes, within 1 code value of a CPU box filter), so only the downscaled bytes are read back. The
    result is the largest size that fits both bounds and keeps the aspect ratio, never larger than the frame.
  - The two seams a custom host may rely on are now documented and pinned for every preset: a preset honours any
    `SwapchainTarget` it is handed, and an empty `DefaultImmediateRenderers` composes no overlay draws.
  - Swapchain images are now created with `TransferSource` (and `Sampled`, for the downscale) when the surface
    supports them.
  - The frame that serves a request costs a fraction of a millisecond more than an idle one (median at most 0.33 ms in
    the engine's cost test; it did not grow with the frame size). A first capture also allocates its staging buffer and,
    for a bounded request, its downscale target.

  **What to update:**
  - Code that read a file right after the next `Update`, or assumed the task was complete when that frame returned,
    must await the `CaptureAsync` task.
  - A game that grabbed the frame through `CaptureAsync(path)` and decoded the PNG back can use
    `CaptureAsync(new CaptureOptions())` and `RenderTargetPixels.Data`; one that downscaled a full capture on the CPU
    can set `MaxWidth` / `MaxHeight`; one that copied the frame every tick to have a before-UI picture can request
    `CapturePoint.BeforeOverlay` instead.
  - A test that asserts a preset's exact stage list gains one `CapturePointStage`.
  - A custom composition that wants before-overlay captures adds `.AddCapturePoint(context.SwapchainTarget)` ahead of
    its `.AddImmediate(...)`; without it such a request faults with `InvalidOperationException`.
  - A capture point on a pipeline-owned target needs that target created with `RenderTargetUsage.Sampled` to serve a
    bounded request; without it (or on a surface without `Sampled` swapchain usage) a bounded request faults with
    `NotSupportedException`. A swapchain with no `TransferSource`, or a format other than 8-bit RGBA / BGRA, faults
    every capture with `NotSupportedException` (logged once, event 2127) instead of recording an invalid copy or
    writing the bytes as RGBA.
  - The samples host's `CaptureOptions` (the `--capture` run's settings) is now `CaptureRunOptions`, so the name is
    free for the engine type; only a game that copied the host's `CaptureRun.cs` is affected.

## 0.109.0

### Arcodiant.Empyrean

- **Large-world coordinates, the whole model in one place.** The entries below add the
  pieces; the *Large-world coordinates* section of `docs/AGENTS.md` is the guide to read: listing a space,
  `WorldFrame`, frame-local queries, spawning far away through `DoubleTransform3D`, the step notification,
  and what the other packages do (rendering, physics, audio, particles, DDGI) and where they stop
  (navigation is unavailable in a large-world space; a farther depth band is raster-lit and draws only
  under reversed depth). The `Empyrean.Samples.Space.LargeWorld` sample flies 100 km between two stations
  with a window onto space.
- **New: double-precision 3D roots composed relative to a large-world frame.** List a
  space's scene in `Empyrean:LargeWorld:Scenes` (`LargeWorldOptions.Scenes`) and give a 3D root a
  `DoubleTransform3D` (a `DoubleVector3` position; orientation and scale stay in `Transform3D`, which it
  requires along with the new engine-written `DoubleWorldTransform`). Its `WorldTransform` is the double
  position minus the space's frame origin, subtracted in double, so it keeps millimetre precision 100 km
  out. `WorldFrame` marks a space's focus; `IWorldFrames` reports whether a space is framed, its origin
  and its focus. A `DoubleTransform3D` below a spatial ancestor or in an anchored scene throws. In an
  unframed space it truncates to float and warns once past 10 km. Nothing changes for code that doesn't
  opt in. Per frame the pass adds one component lookup per 3D entity and allocates nothing.
- **Changed: a double root's `Transform3D` writes reach its `DoubleTransform3D`.** The
  world-transform pass now writes each double root's frame-local position back to
  `Transform3D.Position`, and a `Transform3D.Position` that game logic or physics changed is mapped out
  to the double after every fixed step and at the head of the next frame's pass. Only a changed value is
  mapped, so a distant root nobody writes keeps its double bit-exact. A write to `DoubleTransform3D`
  wins over a same-step `Transform3D` write, as a teleport. Each fixed step adds one pass over the
  double roots; it allocates nothing.
- **New: large-world frames step with their focus, and say so.** A framed space's
  origin follows its `WorldFrame` focus: past `LargeWorldOptions.StepTrigger` (2048 m) on any axis it
  moves by whole `StepGrid` (1024 m) cells, translation only, inside the world-transform pass
  (`Empyrean:LargeWorld:StepGrid` / `StepTrigger`). Doubles are untouched; every frame-local
  `Transform3D` and `WorldTransform` in the space shifts by `−offset`. **What to update:** anything that
  keeps frame-local positions across frames subscribes to the new `IWorldFrames.FrameStepped`
  (`Action<string spaceKey, DoubleVector3 offset>`) and shifts them by `−offset`; engine-side state
  implements the new `IWorldFrameListener`, discovered among services and systems. **Behaviour change:**
  a plain float 3D root of an unanchored scene in a framed space now gets a `DoubleTransform3D` on first
  sight, its `Transform3D` read as frame-local to the origin its scene was last composed under, and
  `MoveEntity(keepWorldPose: true)` between spaces re-expresses through both frame origins. Spawn at an
  absolute position by setting `DoubleTransform3D` yourself. Steady state allocates nothing; a
  promotion pass costs about two ordinary passes for the roots it promotes.
- **New: `ISceneManager.GetWorldSpaceKey(sceneId)`.** The world space a scene belongs to: its group root
  while that root is active, else the scene itself. Collision worlds and large-world frames share it.

### Arcodiant.Empyrean.Audio

- **3D sound holds 100 km out.** When the `AudioListener` entity has a `DoubleTransform3D` (so a `DoubleWorldTransform`), `AudioSpatialSystem` hands the backend the listener at the origin and every emitter position relative to it, subtracted in double for emitters that have a `DoubleWorldTransform` too. Positions, distance attenuation and pan stay precise however far the world origin is. **Behaviour change:** with a double listener, `IAudioService.ListenerPose` reports the origin, and positions in `VoiceStarted` / `VoiceEnded` stay the entity's world-matrix position. A float-only listener behaves exactly as before. An emitter without a `DoubleWorldTransform` beside a double listener is offset by the listener's float world position (precise only near the frame origin).

### Arcodiant.Empyrean.Graphics

- **A depth band can follow its camera's pose.** New `CameraDepthBand.FollowCamera` (default `false`):
  when set, the band's view comes from the owning camera's `WorldTransform`, read at draw time after the frame's
  transforms compose, and `World` is ignored. A carrier window needs no per-frame
  `bands[0] = bands[0] with { World = ... }` copy and can't be a frame stale across a frame step. Existing bands
  are unchanged. `DrawnCamera.Band` / `BandAt` report the followed view.

- **A region DDGI volume keeps its probes across a large-world frame step.** On
  `IWorldFrames.FrameStepped` the volumes of regions associated with the stepped space translate
  their `DdgiProbeVolume.Transform.Origin` by `-offset`, so each probe stays at the same absolute
  position. A step that is a whole multiple of the probe spacing (any power-of-two step on a
  power-of-two-spaced volume, such as the default 1024 m grid) keeps every probe and its history;
  any other step drops the history so the grid reconverges. Don't move the volume yourself in a
  `FrameStepped` handler. A camera-following volume is not covered yet.

- **Particle fields and emitters work far from the origin and through a frame step.**
  A `ParticleField` keys its cell window from the frame origin plus the camera in double, so its
  star pattern is the same 100 km out as at the origin, and the stars it writes are frame-local.
  `ParticleEmitter` particles already alive when a framed space steps are translated by the step on
  the GPU pool, so they stay where they were in the world; turbulence is sampled at a world-anchored
  point, so it does not jump. **To update:** nothing for the stages; a hand-run field or emitter
  kernel built from the shipped SPIR-V needs the new push layout (field 112 bytes, emitter 64).
  `ParticleParallaxField` is Mode2D and unframed, so it is unchanged.

- **A large-world frame step keeps rendering history.** When a framed world space steps
  (`IWorldFrames.FrameStepped`), graphics shifts the state it holds across frames by the step: the
  depth prepass's previous world matrices and camera origins, the ray-traced denoisers' camera
  history, and every `InstancedBatch`'s `InstanceStore` in that space (its transforms and motion
  history, with the whole store marked dirty). The frame after a step matches the one before it; the
  denoisers no longer read a step as a camera cut. **To update:** don't shift `InstanceStore`
  transforms yourself on `FrameStepped` — the engine already has, and a game-side shift would move
  the instances twice. Instance positions you write after a step are frame-local in the new frame,
  like every other `Transform3D` write.

- **A large-world interior can show space through its windows with one camera pose.** Anchor
  the interior scene to the carrier (a `DoubleTransform3D` root in the framed space) and give the
  interior camera one `Camera.FartherBands` entry whose `Scene` is the space scene; each frame copy the
  camera's own `WorldTransform` into the band's `World`. Anchored, the camera's pose is already
  frame-local in the space, so the far band draws precisely 100 km out and stays put across a frame
  step. No new API. **The far band is raster-lit**: the prepass and the traced stages run against the
  camera's own band only. See *A window from a large-world interior onto space* in `AGENTS.md`.

- **The depth prepass transforms camera-relative, so the traced passes hold far from the
  origin under `DepthConvention.Standard` too.** Its vertex stages subtract the camera's position
  from each instance's translation and project through a view-projection with no translation, in
  place of one combined view x projection whose clip z and w rows rounded apart out there. At 20,000
  units 15 of 1,048,576 shadow texels now differ from the frame at the origin, against 657,976
  before; standard-Z now matches reversed-Z at 20,000 and 100,000 units. **Nothing to change** in a
  game that uses the stages or presets; the reversed-Z workaround recommended earlier is no
  longer needed. A depth pass of your own that feeds the traced passes should transform the same way
  (see *the traced passes far from the origin* in `guides/custom-render-stages.md`).

### Arcodiant.Empyrean.Navigation

- **Fix: a `NavRegion` in a large-world space now logs an error.** Navigation (DotRecast) is
  float and frame-local, so it is unsupported in a scene whose world space is listed in
  `Empyrean:LargeWorld:Scenes`; nothing said so. `INavigationService` now logs one error per region
  whose scene is in a framed space, when the region is created, registered or loaded. Navigation
  behaves as before. **What to update:** keep navigation in an unlisted space.

### Arcodiant.Empyrean.Physics

- **New: physics runs in frame-local coordinates and a frame step is invisible to it.** `CollisionWorldsService` is an `IWorldFrameListener`: when a space's frame steps, every body and character in that space's world shifts by the negative offset, velocities and sleep state kept. Queries (`Raycast`, sweeps, overlaps) take and return `WorldTransform`-space (frame-local) positions; see the AGENTS guide's gotchas. **Changed (backend authors):** `ICollisionWorldBackend` gains `void ShiftOrigin(Vector3 shift)`; a custom backend adds it (a no-op is correct for a backend that holds no positions).

### Arcodiant.Empyrean.Physics.Jolt

- **Changed: the Jolt backend shifts its world on a frame step.** `ICollisionWorldBackend.ShiftOrigin` is implemented: every body, a character's inner body and every character move by the shift without waking anything. No consumer action; it is driven by `CollisionWorldsService`.

## 0.108.0

### Arcodiant.Empyrean.Graphics

- **Camera depth layers — the cross-mode rule is documented, with a recipe**. A 2D backdrop
  behind a 3D scene and a 2D HUD in front now take `Camera.DepthLayer` `-1` and `1`, with `Camera.Order` as draw order
  across modes (a lower-`Order` Mode2D camera draws before a higher-`Order` Mode3D one; equal `Order` keeps Mode3D
  first). `Camera.Order`, `Camera.DepthLayer` and `SceneRenderStage` state the rule, and the "Mode2D is depth-off"
  wording on `Camera2DProjection` / `OrthographicProjection` is corrected (Mode2D is depth-tested, with depth from
  `ZIndex`). **What to change:** a game that kept a Mode2D backdrop behind 3D with a tagged `SceneRenderStage`, a
  depth clear and a second stage can delete that composition and run a stock preset with a layer `-1` backdrop camera
  (the `render-targets` guide section "A 2D backdrop and HUD around a 3D camera" keeps the tagged form as the
  fallback for a hand-composed pipeline). Read the banded-depth, sky and ray-traced-preset rules in the guide's
  gotchas before relying on layers with a sky or a custom post that reads `scene.depth`.

- **The first-person view layer draws into the shared scene depth as the nearest depth layer**.
  `GraphicsOptions.ViewLayerTag` now maps onto the top `Camera.DepthLayer` band (a 2⁻⁴ slice of `scene.depth`)
  instead of a depth target of its own: the presets no longer declare or clear `scene.depth.view`, and a
  view model at near 0.01 keeps depth precision at 2 m. Still drawn over the world, still depth-tested among
  its own meshes; under the traced presets it keeps its own full-range prepass, trace and denoise. While a
  view layer is configured the world cameras' depth bands end at 15/16, so a depth reader that uses
  `SceneCameras.Drawn` should pass `GraphicsOptions.ViewLayerTag` as the new optional `viewLayerTag` argument
  to get the stage's bands. `SceneRenderStage` and `ParticleRenderStage` gain an optional `viewLayerTag`
  constructor argument the presets set; a hand-composed pipeline that draws a view layer into the world's depth
  passes it on both. A custom stage that read `scene.depth.view` by name must read `scene.depth`. `StandardHdrTargets.Depth`, the depth handed to `StandardHdrOptions` hooks, now includes the view layer's band when single-sampled (it is the shared buffer); under MSAA it is still the sample-zero resolve taken before the view layer draws.

- **Ray-traced presets: a Mode3D camera on a non-primary depth layer is now raster-lit, and leaves the world camera's traced buffers alone**. Previously it competed with the world camera in the shared depth prepass and, at a higher `Order`, overwrote its traced shadows and AO. Now the prepass and every traced stage skip it, and it draws with raster lighting (an unshadowed sun, no traced AO, reflections or GI; point and spot shadows still apply). The camera that fits the sun's cascades and ranks the point and spot lights is now the one on the primary depth layer, not simply the lowest `Order`. **What to update:** nothing for a scene with one depth layer, for Mode2D cameras, or for the view layer; a Mode3D camera you put on another layer under a traced preset no longer shows the world's traced shadows.

- **A camera can draw several depth bands: `Camera.FartherBands`**. New `CameraDepthBand`
  (`Scene`, `World`, `ProjectionMatrix`, `Scale`, `View`, const `Width` = 2⁻¹⁰): each is a pass over its own
  scene, from its own pose, with a projection fitted to the band, drawn into the same depth buffer beneath the
  camera's own view, farthest first. The farthest sits at the layer slot's minimum with a power-of-two width,
  so its depth matches a single-band render bit for bit. Reversed-Z, Mode3D only: under standard-Z the stage
  logs an error once and draws the camera alone. `DrawnCamera` gains `FartherBandCount`, `BandCount`,
  `Band(i)`, `BandAt(depth)` and `View`; new `DrawnDepthBand` (`DepthMin`, `DepthMax`, `View`, `Projection`,
  `Contains`, `NdcDepth`). **What to update:** nothing for a single-band camera. A depth-reading pass used
  with a multi-band camera reconstructs a pixel with `DrawnCamera.BandAt(depth)`, not the camera's own band.

- **Sky and ray-traced presets honour `Camera.DepthLayer`.** A layer farther than
  the primary now draws whole (opaque, blended and Mode2D) in the `SceneRenderPass.Opaque` instance, before
  the sky, and a nearer layer whole in the `SceneRenderPass.Blended` instance; the primary splits as before.
  So a Mode2D backdrop at `DepthLayer = -1` replaces the sky where it covers it, and a HUD layer draws over
  the world's blended content. With one layer present nothing changes. **What to update:** a custom
  pipeline splitting `SceneRenderStage` around a stage of its own gets the same split. A back layer's blended
  sprite over no opaque backdrop is painted over by the sky. Under the ray-traced presets keep Mode3D
  cameras on one layer (see `AGENTS.md`).
- **`SceneRenderStage` draws cameras by `Order` across modes.** Mode3D and Mode2D cameras are now
  one sequence by ascending `Camera.Order`, each running its own opaque / tile / blended sub-passes; before, every
  Mode3D camera drew, then every Mode2D camera, whatever the `Order`s. Equal `Order` keeps Mode3D first, so a
  scene with one mode, or with every Mode2D camera at an `Order` above the Mode3D ones, draws as before.
  `SceneCameras.Drawn` lists cameras in the same order. **What to update:** a Mode2D camera with a lower
  `Order` than a Mode3D one now draws first (it used to draw last); give it a `DepthLayer` to keep it behind or
  in front where they overlap.

- **Soft particles and depth readers read banded scene depth**. With more than one
  `Camera.DepthLayer` present, `scene.depth` holds each camera's depth in its own band. Soft particles
  (`ParticleRenderable.DepthFadeDistance`) now remap by the camera's band before linearising, so their fade is
  the same as on one layer; no API change. A hook that reads `StandardHdrTargets.Depth` (an effects stage's
  ink outline) remaps with `DrawnCamera.DepthMin` / `DepthMax` from `SceneCameras.Drawn`. The traced stages and
  the depth prepass stay full-range, so traced shadows and AO are unchanged by layers. **What to update:**
  nothing with one layer; a custom depth-reading pass used with several layers applies
  `z_ndc = (depth - DepthMin) / (DepthMax - DepthMin)` first.

- **`Camera.DepthLayer`** (`int`, default `0`): a higher layer always draws over a lower one on the
  same target, whatever `Camera.Order`, in one depth buffer. Each layer present gets its own viewport depth
  band per frame; with one layer present (any value) the band is `[0, 1]` and rendering is unchanged.
  `SceneRenderStage` and `ParticleRenderStage` draw in the band; `DepthPrepassStage` and `SkyboxStage` stay
  full-range. **What to update:** nothing unless you use more than one layer. A pass that reads raw
  `scene.depth` with cameras on several layers must remap it: `z = (depth - DepthMin) / (DepthMax - DepthMin)`.
- **`DrawnCamera.DepthMin` / `DepthMax`**: the camera's depth band, and `DrawnCamera.Viewport(extent)` now
  carries it as `MinDepth` / `MaxDepth`.

## 0.107.1

### Arcodiant.Empyrean.Ui

- **Widget-local UI action handlers.** A handler component placed directly on a
  `ButtonSpec`, `SliderSpec` or `TextFieldSpec` entity runs as an anonymous action owned by that widget,
  with no `UiAction` entity or action name. It runs on the widget's primary event (click, value changed),
  or the one named by its `Event` field. New `IHasHandlerEvent { string? Event }` lets a custom handler
  component take `Event` (`"OnClick"`, `"OnValueChanged"`, `"OnSubmit"`). Handlers see `ActionName` as
  `"<key>.<EventField>"`. They run before a scene action or global subscriber of a name set on the same
  event. Misauthored ones fail the load (unknown `Event`, payload mismatch, a spec with no events, `Event`
  on a `UiAction` entity). See the UI actions guide.
  - **Names or handlers, not both.** A spec-authored `OnClick`, `OnValueChanged` or `OnSubmit`
    that names an action on an event that also has widget-local handlers fails the load, per event and
    on the merged entity. A name set from code still resolves at fire time and the local handlers run
    instead.

### Arcodiant.Empyrean.Ui.Handlers

- **`Event` on the four handlers.** `OpenScreen`, `CloseScreen`, `Quit` and `PlaySound` implement
  `IHasHandlerEvent`, so a component placed directly on a button, slider or text field picks the event it
  runs on (`"Event": "OnSubmit"`); unset runs on the widget's primary event. On a `UiAction` entity a set
  `Event` fails the load.

## 0.107.0

### Arcodiant.Empyrean.Graphics

- **New: `StandardHdrOptions.AfterOpaque` and `CompositeBlend`.** `AfterOpaque` is a
  `Func<StandardHdrTargets, IRenderStage>` that runs a game stage after the opaque world pass and the sky, before blended draws
  and particles, on `StandardHdr`, `StandardHdrSkybox` and `StandardHdrShadows`. It gets the scene colour to draw into (`Hdr`, at
  the AA sample count) and opaque-only, single-sampled `Depth`, `Mask` and `Normal`; `Effects` and `FinalStage` still get the
  full outputs, blended mask included. Under MSAA it costs a second sample-0 resolve set. On `StandardHdr` setting it splits the
  world pass into opaque and blended halves; without it frames are unchanged. Use it for ink and other passes that belong
  under transparents, and write the colour as linear HDR (it still goes through bloom and tonemap).
- **New: `CompositeStage` takes a `CompositeBlend` and builds at its output's sample count.**
  `CompositeBlend { None, Alpha }`: `None` (default) overwrites as before, `Alpha` is straight alpha over. `AddComposite`
  overloads and the `CompositeStage` constructor gain a trailing `blend` parameter, best passed by name
  (`blend: CompositeBlend.Alpha`). The pipeline now takes the output target's sample count, so a full-screen pass can draw into a
  multisampled target (the shader runs once per pixel and writes every covered sample; inputs stay single-sampled). A blended
  composite reads its output, so give it a clear or an earlier writer; a composite can't sample its own output.
  **What to update:** nothing; existing composites are unchanged.
- **Custom post on the `StandardHdr*` presets.** A game with its own final stage
  (ink outlines, a cel look, its own display map) no longer copies a preset. Pass `StandardHdrOptions` to `StandardHdr`,
  `StandardHdrSkybox` or `StandardHdrShadows` to opt in to a mask and a normal output and to supply the final stage; read the targets
  as single-sampled depth, mask and normal at every `AntiAliasing` level (sample 0, never averaged); put per-frame data in the
  stage with `CompositeStage.SetParameters`; take the projection from `SceneCameras.Drawn`; and have your fragment variants return
  `StandardFragmentOutput` so they keep writing the mask and normal. **What to update:** nothing is required, and every existing
  pipeline, material and shader behaves as before. A hand-copied preset can be replaced by the options overload; a variant that
  must write the mask or normal should be recompiled to return `standardOutput(input, color)`. The bullets below list each piece, and
  the render-targets guide and the custom-fragment-shader recipe in `docs/` walk through them end to end.
- **New: `StandardHdrOptions` on `StandardHdr`, `StandardHdrSkybox` and `StandardHdrShadows`.**
  A third overload `(builder, context, StandardHdrOptions)`; the two-argument presets are unchanged, and empty options
  compose the same pipeline. `Mask` / `Normal` (formats `MaskFormat` = `R8Unorm`, `NormalFormat` = `Rgba16Float`) make the
  world pass write them; `Effects` adds your stage after particles and before the view layer; `FinalStage` replaces the
  tonemap, after bloom and before the overlay the preset still adds. Both are `Func<StandardHdrTargets, IRenderStage>`:
  `StandardHdrTargets` holds `Hdr`, `SceneDepth`, and single-sampled `Depth`, `Mask?`, `Normal?` (sample 0 under MSAA), plus
  `SampleCount` and `DepthConvention`. The final stage must write `context.SwapchainTarget`. If you call these presets
  through reflection (`GetMethod("StandardHdr")`), pass the parameter types: the name is now overloaded.
- **New: `SceneCameras` and `DrawnCamera`**. `SceneCameras.Drawn(scenes, entities, cameraTag, convention, list)` lists the cameras a `SceneRenderStage` with that camera tag draws, in its draw order (Mode3D by `Camera.Order`, then Mode2D; ScreenSpace cameras and empty `ViewportRect`s left out), each with its `ViewportRect`, `Viewport(extent)` / `Scissor(extent)` and `Projection` (`Camera.ProjectionMatrix` with the depth convention applied, the matrix the stage drew with). `SceneCameras.Matches` is the tag rule alone. A post stage that walked `ComponentsInActiveScenes<Camera>()` for "the first untagged Mode3D camera" should call `Drawn` instead and take the camera it wants; view distance is `Projection.M43 / (depth + Projection.M33)` under both conventions. Every engine stage that follows the scene stage's cameras now uses this rule; `SkyboxStage` now draws its cameras in `Camera.Order` too, as the scene stage does (only visible where two cameras' viewports overlap).
- **`SceneRenderStage(normalOutput:)`**. An optional colour attachment that receives, for every opaque pixel, the normalised world-space interpolated vertex normal (`w = 1`) that `DepthPrepassStage(normalOutput:)` writes for it; a position-only mesh writes the prepass's derivative normal. Attachment order is `[colour, mask?, normal?]`, so the normal is attachment 2 with a `maskOutput` and attachment 1 without. Blended draws leave it untouched, a cutout's clear texels write nothing, and it is multisampled with the stage. Without it nothing changes. New `SceneRenderStage.NormalOutput` property.
- **New: `SampleZeroResolveStage` (03).** A non-averaging resolve for multisampled colour
  targets that hold identity data (a mask id, a packed normal). `new SampleZeroResolveStage((maskMs, mask), (normalMs, normal))`
  copies sample 0 of each source (1 to 4 pairs, one full-screen pass) into the 1x output of the same format
  (`R8Unorm`, `R16Float`, `Rgba16Float` tested). Compose it after the last stage that draws into the sources.
  A 1x source, a multisampled output or a format mismatch fails at `Build`. Use `MultisampleResolveStage` for
  colour that should be anti-aliased.
- **Changed:** a multisampled colour render target may now be created `Sampled` (it was refused); read it through
  a `sampler2DMS` / `Texture2DMS`, as multisampled depth already could be.
- **New: per-frame parameters for `CompositeStage`.** Construct with `parameterBytes` (0 to 112,
  default 0 = unchanged) or use `AddComposite(output, input, spirv, parameterBytes, out var stage)`, then call
  `stage.SetParameters(ReadOnlySpan<byte>)` once a frame. The fragment shader gets a push-constant block: scaled time (`float`,
  offset 0), a reserved word (4), output width and height (`uint`, 8 and 12), then your bytes from offset 16.
- **Fragment-variant output contract: `StandardFragmentOutput`**. The `empyrean` Slang module adds `struct StandardFragmentOutput { float4 color : SV_Target0; float mask : SV_Target1; float4 normal : SV_Target2; }` and `standardOutput(input, color)` (plus `standardOutput(input, color, sceneNormal)` and `standardSceneNormal(input)` for a variant that discards or branches first), which fill `mask = input.maskWeight` and the scene normal, the values the standard shader writes. Return it from a variant and overwrite any field, the mask included. **What to update:** nothing is required. A bare `float4 : SV_Target` variant keeps building, but on a stage with a `maskOutput` or `normalOutput` it now leaves those attachments untouched (they keep their earlier value instead of an undefined one) and logs a warning once (EventId 2125); recompile it against this module and return `standardOutput(input, color)` to write them. A variant that declares its own `SV_Target1` mask stays valid and silent. In a stage with `normalOutput` and no `maskOutput` the normal is location 1, so there a variant writes it by declaring its own `float4 : SV_Target1`.
- **Depth resolves under MSAA, by sample 0.** `io.Resolve(depth, output)` now accepts a
  multisampled depth attachment (declared `DepthAttachment`) into a 1× texture of the **same depth
  format**; it records a `SampleZero` resolve, so a resolved depth is always one a surface really had,
  never a blend. The resolved depth ends in the depth-attachment layout; a later stage samples it by
  declaring it a `SampledInput` (use a nearest sampler). Compose it with
  `MultisampleResolveStage(color, colorOutput, depth, depthOutput)` /
  `builder.AddResolve(color, colorOutput, depth, depthOutput)`, or depth alone with
  `MultisampleResolveStage.DepthOnly(depth, depthOutput)` / `builder.AddDepthResolve(depth, depthOutput)`.
  Colour resolves are unchanged (`Average`). A resolve of colour into a depth target, depth into
  colour, or depth into a different depth format now throws at `Build`.

## 0.106.5

### Arcodiant.Empyrean.Diagnostics

- **Added: show and hide individual debug HUD panels.** New **`IDebugHudPanels`** service (registered by `AddEmpyreanDiagnostics`) lists the panels in HUD order and shows, hides or toggles one by name (`SetVisible`, `Toggle`, `TryGetVisible`, `Reset`); an unknown name returns `false`. A panel is the metric block (`Metrics`), the frame-time section (`FrameTime`), the audio sections (`Audio`) or one `IDebugHudContributor`, named by the new default interface member **`IDebugHudContributor.Name`** (the type's name unless overridden; a duplicate is logged and suffixed `#2`). A hidden panel isn't composed and takes no space, and a change shows on the next frame. New **`DebugHudOptions.HiddenPanels`** (`string[]`, bound from `Empyrean:DebugHud:HiddenPanels`) hides panels at startup; `FrameTime.Enabled` and `Audio.Enabled` still apply, so a built-in panel draws only when enabled there and not hidden. **What to update:** nothing; override `Name` on a contributor to give players a friendlier panel name.
- **Changed: debug HUD panels are capped in width, and each column is only as wide as its own widest panel.** New **`DebugHudOptions.MaxPanelWidth`** (default `480` px of content, `0` or less for no cap; bound from `Empyrean:DebugHud:MaxPanelWidth`). A section title, line or bars caption wider than it ends in an ellipsis instead of widening every panel; bars and sparklines are never cut, and one wider than the cap widens its panel. With column overflow, columns no longer share one width. Layout measures first and only slices a line that is over the cap, but a capped line allocates a new string at each refresh. **What to update:** nothing; set `MaxPanelWidth = 0` for the old uncapped width, or raise it for longer lines.
- **Changed: debug HUD panels that would run past the window's bottom edge flow into further columns.** A panel that would cross the bottom edge, less the margin, starts a new column beside the last: left to right from `TopLeft`, right to left from `TopRight`. Panels are never split, the order down then across is the old order, and a resize re-flows on the next frame. New **`DebugHudOptions.Overflow`** (`DebugHudOverflow.Columns`, the default, or `None`), bound from `Empyrean:DebugHud:Overflow`. A stack that fits the window draws as before. **What to update:** nothing; set `Overflow = DebugHudOverflow.None` to keep the single column.

## 0.106.4

### Arcodiant.Empyrean.Graphics

- **Docs: `ShadowOptions.NormalOffset` also offsets the traced rays.** Documentation
  only, no behaviour change. Besides the cascade, point and spot receiver offset (per-frame), it is the
  ray-origin offset of the traced shadow and AO rays (`RayQueryVisibilityStage`), the GI gather rays
  (`RayTracedGlobalIlluminationStage`) and the reflection rays (`RayTracedReflectionStage`), with a
  tMin of half of it (at least 0.001). Those stages read it once at initialise, so a runtime change
  reaches the traced rays only on a pipeline rebuild. DDGI probe rays do not use it. Raising it clears
  far-range traced speckle but can make GI leak through thin geometry and detach contact reflections.

## 0.106.3

### Arcodiant.Empyrean.Graphics

- **New: a steady lean on Bend offset fields.** `OffsetField.Lean` (a `float`,
  default `0`) is a constant bend in `Amplitude`'s units beside the swing, for `Bend` and
  `BendObjectSpace`: a vertex now moves by `Strength × lever^Stiffness × (Lean × VertexOffsetParams.Lean
  + Amplitude × wave)` along the field's direction (its own when set, else the scene's), so a plant bows
  downwind and swings about the bent pose, in the scene pass, the depth prepass and every shadow map.
  `Shimmer` ignores it. `OffsetField.Bend(…)` and `OffsetField.BendObjectSpace(…)` gain an optional
  `lean` argument, scene JSON accepts `"Lean"` beside `"Amplitude"`, and a new
  `VertexOffsetParams.Lean` (default **1**) scales the lean alone each frame, so a gust can bow plants
  further than it flutters them. A field with `Lean = 0` renders exactly as before.
- **Changed: `OffsetField` is 48 bytes, not 32.** `Lean` sits at offset 32 and the struct
  pads to 48 to match the shader's `std430` layout. **Consumer action:** if you build a
  `StorageBuffer<OffsetField>` yourself, or depend on the struct's size or on
  `VertexOffsetFrameData` (now 48 bytes, with `Scales.X` the lean multiplier), recheck it. Content that
  goes through `VertexOffsetFields` and scene JSON needs no change. `VertexOffsetParams` now has a
  parameterless constructor so `Lean` can default to 1: `new VertexOffsetParams { … }` gets 1,
  `default(VertexOffsetParams)` gets 0. The factories' new optional `lean` parameter changes their
  signatures, so rebuild anything compiled against the old ones (source compiles unchanged).
- **Docs: `OffsetField.Frequency` is radians per second.** It was documented as
  "oscillations per second"; the shader has always multiplied scene seconds by it directly, so 1 swings
  once every 2π ≈ 6.28 s. **Only the documentation changed**: content tuned against the old wording
  keeps its speed. The wave's spatial wavelength is now documented too: about 13 m (wave number
  ≈ 0.485 rad/m along (0.35, 0.17, 0.29)).
- **Fixed: a `BendObjectSpace` mesh with an alpha cutoff bends around its own base in the depth
  prepass.** The prepass's cutout fork read a `BendObjectSpace` anchor as if every instance sat
  at the origin, so an alpha-tested `MeshInstance` placed elsewhere wrote prepass depth (which the traced
  shadow and AO rays start from) from a differently bent copy than the one the colour pass drew.

## 0.106.2

### Arcodiant.Empyrean.Input

- **Look up a handle by its content id.** `IInputRebinder` gains `TryGetAction(string id, out ActionId)`, `TryGetAxis` and `TryGetMode` (additive; the `bindings.json` `"id"`, or the mode name; case-sensitive; `false` when absent or before the rebinder has initialised). Replace any `Actions.First(a => a.Id.DebugName == ...)` with these -- `DebugName` is debug-only. Handles are stable across rebinds, so resolve once in `Initialise`. Anything implementing `IInputRebinder` yourself must add the three methods.
- **A capture cancels itself, and the UI stays out of it.** `CaptureFilter` gains
  `CancelKey` (default `Key.Escape`) and `CancelButton` (default `GamepadButton.B`), appended after
  `WrapAs`, plus `CaptureFilter.CancelHoldSeconds` (1 s). Esc now cancels any capture (the task
  completes with `null`) instead of being captured as `KeyBinding(Escape)`; set `CancelKey = null` to
  capture it. B cancels on a press when pad buttons aren't accepted, and on a one-second hold when
  they are (a tap still binds B); set `CancelButton = null` to keep the old behaviour. New
  `IInputRebinder.IsCapturing` is true while a capture is open and for the rest of the frame it ended
  in; the retained UI reads it (see the Ui changelog). **What to update:** delete a "reject
  Escape" check on a captured binding, a capture timeout used as the pad's way out, a
  `GamepadNavigation = false` toggle around a capture and a "capturing" check in a
  `CancelRequested` handler. A custom `IInputRebinder` implements `IsCapturing`.
- **Docs: a raw input source registered from the host builder takes GLFW's slot.** With
  `UseGlfwHost()`, engine defaults replay after `ConfigureServices`, so `AddEmpyreanInputGlfw()`'s
  first-wins `AddService<IRawInputSource, GlfwInputSource>()` drops itself when your code has
  registered any `IRawInputSource` there, `AddSingleton` included: no real keyboard or mouse. To
  add a source beside GLFW's, queue a plain `AddSingleton<IRawInputSource>(...)` through
  `ConfigureEngineDefaults` after `UseGlfwHost()`. No behaviour change; `IRawInputSource`, the
  composition recipe and the testing recipe now say which path gets which.
- **New: capture into a gesture binding, and axis conflicts.** `CaptureFilter` gains
  `WrapAs` (`GestureKind?`, appended, default `null`): with it set, `CaptureNext` returns a captured
  key or pad button as a `GestureBinding` of that kind, and does not capture mouse buttons, scroll,
  triggers or sticks, which cannot carry a hold. `IInputRebinder` gains `CheckAxisConflicts(activeModes)`
  returning `AxisBindingConflict` (new record): two axes on one trigger or stick component, or an axis
  against a trigger or stick-direction action on the same control. `CheckConflicts` is unchanged.
- **New: pad-family button labels and prompts for the UI's confirm and cancel.**
  `BindingDisplayFormatter.Format(GamepadButton, PadFamily)` gives the label printed on that
  family's pad (`A` is "Cross" on PlayStation, "B" on Nintendo; bumpers, sticks, Back / Start and
  Guide too), and `IBindingDisplayFormatter.Format(IActionBinding, PadFamily)` (default interface
  method, ignores the family) applies it to pad buttons, triggers ("L2", "ZL") and pad-button
  gestures. `IPromptResolver` now passes the player's family, so a pad `PromptInfo.DisplayLabel`
  reads "Cross" rather than "A" on a PlayStation pad (glyph ids stay positional).
  `IPromptResolver.ResolveUiPrompt(UiVerb, PlayerId)` (new `UiVerb.Confirm` / `Cancel`) returns the
  prompt for the UI's own select and back: `gamepad.button_a` / `gamepad.button_b` labelled for the
  family on a pad, `keyboard.enter` / `keyboard.escape` otherwise. `IPromptResolver` gains a member,
  so a game's own implementation must add it.
- **Fixed: `IInputRebinder`'s roster is valid in other services' `Initialise`.**
  `IInputRebinder` now extends `IService`, so a service, system or manager that injects it is
  initialised after the rebinder, which loads `bindings.json` and the saved overrides in its own
  `Initialise`. `Actions` / `Axes` / `Modes` were silently empty there before. They are empty only
  before the rebinder has initialised (a constructor, or a type that does not inject it). The lists
  are now built once and reused until the bindings change, rather than rebuilt on every read; a
  rebind or reset yields fresh snapshots. What to update: delete any resolve-on-first-`Update`
  workaround and resolve handles in `Initialise`.

### Arcodiant.Empyrean.Ui

- **The UI stands down during a rebind capture.** While `IInputRebinder.IsCapturing` is
  true, the retained UI's keyboard navigation (Tab, arrows, Enter) and built-in pad path (d-pad, left
  stick, A, B, right-stick scroll) do nothing, and Esc / B set `WasCancelConsumed` instead of raising
  `CancelRequested`; a stick still pushed when the capture ends must come back before it navigates.
  **What to update:** a Controls page drops its `GamepadNavigation = false` toggle around a capture
  and the "capturing" check in its `CancelRequested` handler.

## 0.106.1

### Arcodiant.Empyrean.Graphics

- **New: soft particles.** `ParticleRenderable`, `ParticleEmitter`, `ParticleField`
  and `ParticleParallaxField` gain three `float` fields, all default `0` (off, output unchanged):
  `DepthFadeDistance` fades a blended (`Additive` / `Weighted`) batch out over that many world units as it
  nears the scene depth behind it (linear view depth; the depth includes the stage's Cutout batches), so a
  billboard crossing the ground or a wall shows no hard line; `CameraFadeNear` / `CameraFadeFar` fade it
  out by radial distance from the camera (active when far > near), so a puff blown through the camera
  fades instead of popping at the near plane. Cutout batches ignore both. Works at every MSAA sample count
  (per pixel, against the farthest sample) and under both depth conventions. The depth fade needs a
  pipeline-owned `Depth32Float` depth, which every engine preset has; otherwise it is skipped and a
  warning is logged once. **Also:** the scene depth of a pipeline with a particle stage is now created
  with the sampled usage bit, and a multisampled *depth* render target may now be `Sampled`
  (`CreateRenderTarget` still rejects a multisampled colour one).
- **Changed: particles fog.** Every particle batch `ParticleRenderStage` draws (renderables, emitters, fields, parallax fields; in the `StandardHdr*` presets and through `AddParticles` in your own pipeline) now fogs per fragment from the scene's `DistanceFog`, exactly like a mesh at the same position: same colour source, sun lobe, falloff, height falloff and receiver mask (the batch's `RenderLayerMask`, None counting as All, against `DistanceFog.RenderLayerMask`). `Cutout` and `Weighted` blend toward the fog colour (a `Weighted` puff keeps its alpha); `Additive` fades to zero contribution, `rgb × alpha × (1 − f)`, so **additive effects now dim with distance** and vanish at the fog's end. A scene with no `DistanceFog` renders exactly as before. New public API: `ReceivesFog` (default `true`) on `ParticleRenderable`, `ParticleEmitter`, `ParticleField` and `ParticleParallaxField`; the emitter and field copy it to the renderable they fill, and `false` draws the batch as if there were no fog. These four structs now have a parameterless constructor so the default can be `true`: `new X { … }` gets `true`, `default(X)` gets `false`. The shipped `empyrean_fog.glsl` gains `empyreanApplyFogAdditive(shaded, worldPos, cameraPos, receiverMask)`, the GLSL twin of Slang `applyFogAdditive`. **Consumer action:** if you folded a fog factor into particle `Color` or `Tint` yourself (the earlier interim advice), remove it, or particles are fogged twice. Set `ReceivesFog = false` on any batch that must stay unfogged (one painted on the sky, say).

## 0.106.0

### Arcodiant.Empyrean.Graphics

- **New: bloom on the `StandardHdr*` presets.** A scene-scoped `Bloom` component (`Enabled`, `Threshold`, `Intensity`, `Radius`, `Tint`; `Bloom.Default` is threshold 1, intensity 0.8, radius 0.05, white) adds a soft halo around whatever is brighter than `Threshold` in linear scene colour, before the tonemap. Every field is read each frame, so a flare is a curve on `Intensity` with no pipeline rebuild. Nothing at or below `Threshold` blooms (the soft knee, `0.5 x Threshold`, sits above it). `Radius` is a fraction of the view height: with `Radius = 0.05` the visible halo reaches about 0.08 of the view height, the same from 540 to 1080 px and at any `AntiAliasing`. The overlay and retained UI are never bloomed; the view layer is. The first `Bloom` found across the rendered scenes wins, and a second logs a warning once. New public API: `Bloom`, `BloomStage` and `RenderPipelineBuilder.AddBloom(TextureId sceneColor)` for a hand-composed pipeline (single-sampled, pipeline-owned `Rgba16Float`, after the last scene-colour writer and before the tonemap). Every `StandardHdr*` preset, on every ray-tracing fallback rung, composes the stage before its tonemap. **Absent or disabled, it records no commands and allocates nothing**; the render graph still records one image barrier per frame (scene colour to `General`) and the scene colour carries the `Storage` usage bit. Measured on an RTX 5070 Ti at 1920x1080: about 0.09 ms at `Radius = 0.05` (see `guides/bloom.md`). `Standard` and `PixelView` ignore `Bloom`; selective glow is not part of this release. Docs: new `guides/bloom.md`; the `Additive` flag remarks and the materials guide no longer say there is no bloom. **Consumer action:** none required. To opt in, use a `StandardHdr*` preset and add a `Bloom` to a scene; to replace baked halo sprites, drive `Bloom.Intensity` per frame. A consumer namespace ending in `.Bloom` hides the type, so alias it (`using BloomSettings = global::Empyrean.Bloom;`).

## 0.105.0

### Arcodiant.Empyrean

- **New: compound content-type keys and `ContentTypeContext.Types`.** `AddContentType<T>`
  now accepts a dotted key such as `"theme.json"`: a file name with several dots tries its longest
  registered suffix first (`dark.theme.json` → `theme.json`, then `json`), so a format living in
  `.json` files no longer has to claim every `.json` path. `ContentTypeContext.Types` is the
  `IContentTypeRegistry` resolving the file, so a deserializer can load another typed file (a base
  it extends) through the same cached, async-safe `Load<T>`. `Empyrean.Ui` registers `theme.json`.
  - **What to update:** nothing. Single-extension keys dispatch as before.

### Arcodiant.Empyrean.Ui

- **New: UI themes.** A `*.theme.json` content file holds named styles that widgets share by
  name, a theme can extend another, and the whole UI swaps to another theme in one frame while values
  you set by hand survive. The guide is `guides/themes.md`.
  - **The file.** Styles are keyed `Root`, a widget type (`Button`, `Label`, `Panel`, `Stack`, `Image`,
    `Slider`, `TextField`, `ScrollView`, `ProgressBar`) or `Type.variant`. Fields are named after the
    handle properties (`RestColor`, `SkinTexture`, `Padding`, ...). A theme may `"extends"` another
    (merged by style name, then field by field) and a style may `"extends"` another style, including
    one from the base theme. Fonts are `"path@size"`, textures load as sRGB colour art. Files are parsed
    strictly: an unknown key or field, a field the type doesn't own, a wrong value form, a missing
    parent, an `extends` cycle, or a `"//"` comment key (scene files accept one, themes do not) fails
    the load, naming the theme, style and field.
  - **Loading.** `IUiThemes.Load(path)` (frame thread) returns an immutable, cached `UiTheme`
    snapshot (`Path`, `Generation`, `StyleNames`, `HasStyle`). `IUiThemes.PrepareAsync(path,
    cancellationToken)` does the parsing and image decoding in an `IJobScheduler` job off the frame
    thread; one frame-thread step uploads the textures, loads the fonts, caches the snapshot and
    completes the task, so a prepared theme is never half-loaded. It shares `Load`'s cache and
    de-duplicates concurrent calls. **Call it from any thread; the task completes on the frame thread,
    so an `await` resumes there and may call `SetTheme`. Never block the frame thread on the task**
    (`.Result`, `.Wait()`): that deadlocks. A failure faults the task with `Load`'s
    `InvalidOperationException` and caches nothing.
  - **Applying.** `services.AddUiTheme(path)` sets the startup default, `"UiRoot": { "Theme": "..." }`
    in scene content themes the root its tree joins, and `IUiService.SetTheme(root, theme)` /
    `SetDefaultTheme(theme)` / `GetTheme(root)` work at runtime. `SetTheme` takes the handle
    `Root(...)` returned and throws for anything else. A swap takes effect for the whole root and its
    popup layer at the next style pass, before layout, so no frame mixes two themes. A root with its own
    theme ignores the default.
  - **Resolution.** For each field: an explicit value (spec or setter, kept across swaps), then the
    theme's `"Type.style"` for `Widget.Style`, then `"Type"` (`"Root"` for the root), then, for `Font` /
    `TextColor` only (a `Label`'s colour is `Color`), the nearest container above with an explicit one,
    then the engine default. A `Style` the theme lacks falls back to the type style with a one-time
    warning (log id 6030). Frames with nothing to change resolve nothing.
  - **`Style` and container text.** `Widget.Style` (`string?`) names a variant (`"primary"` selects
    `Button.primary`), and all nine specs gain a `Style` field. `Font` and `TextColor` moved from
    `Button` to `ContainerWidget`, so `Panel`, `Stack`, `ScrollView`, `Popup`, `Slider` and the root
    have them too; defaults are `null` (bitmap font) and opaque white, and `Button` is unchanged. A
    `Slider` and a `Popup` take no theme value for them.
  - **Hot reload.** `IContentRegistry.Reload(path)` on a `.theme.json`, or on a theme it `extends`,
    re-prepares every cached theme built on it and swaps the roots that used the old snapshot
    (`SetTheme` for a root with its own theme, `SetDefaultTheme` for the default) in one style pass.
    Overrides are kept. A reload that fails logs an error (id 6050) and leaves the old theme on screen;
    a later good reload recovers. There is no file watcher: call `Reload` yourself, from the frame
    thread. Only `.theme.json` paths trigger it, not a texture reload.
  - **Colours.** In a theme, `"#rrggbb"` / `"#rrggbbaa"` is an **sRGB display value** (RGB decoded to
    linear, alpha `aa / 255` and linear; `"#808080"` is about 0.2158 linear), or a linear
    `{ "X", "Y", "Z", "W" }` object. **Every colour field on the widget specs** (`RestColor`,
    `TextColor`, `Background`, `Tint`, ...) accepts the same two forms in scene and archetype JSON; the
    object form is unchanged. A malformed value (`"#12345"`, `"red"`, a number) fails the scene load,
    naming the entity key, field and value. The new public `[UiColor]` attribute puts the same
    behaviour on your own `Vector4` field. Scene transform and material hex stays linear and is
    unaffected, as is any other `Vector4`. Hex is 8-bit, so colours that must match linear floats
    exactly (a port that has to be pixel-identical) should use the linear object form.
  - `UiTheme.Generation` belongs to the snapshot: re-applying a snapshot you kept has the same
    `Generation`, and a hot reload builds a new snapshot with a new one.
  - **Behaviour change:** a container `Font` / `TextColor` set in code now reaches the labels, text
    fields and buttons under it that have none of their own, even with no theme. With nothing set,
    nothing changes.
  - **Behaviour change:** `IUiService.Root(scene)` returns the same handle on every call (it returned
    a fresh handle over the same entity), so values set on the root handle persist.
  - Internal parts (a button's label, a slider's handle, a scroll view's track and thumb) no longer
    record style overrides of their own. No pixel changes.
  - **Limitations:** every explicit set counts as an override, even one to the default value, and
    nothing clears an override yet. Specs still merge whole along `extends`, while styles merge field
    by field. There are no per-subtree themes or selector rules.
  - **What to update:** nothing, unless you relied on container `Font` / `TextColor` doing nothing,
    on `Root(scene)` returning a new handle each call, or on reflection that found `Font` / `TextColor`
    declared on `Button` (they are on `ContainerWidget`). If you register your own `AddContentType`
    with key `"theme.json"`, it now collides with `AddEmpyreanUi`'s.

## 0.104.3

### Arcodiant.Empyrean.Graphics

- **Docs: particle emitters under a Mode2D camera.** `guides/particles.md` now says what a `ParticleEmitter` does in a Mode2D scene today, checked by GPU tests: it draws, on the `StandardHdr*` presets only (on `Standard` or `PixelView`, compose `AddParticleEmitters()` before the scene stage and `AddParticles(...)` after it; the guide shows the composition). It draws over every blended sprite whatever its `ZIndex`, is hidden by an opaque sprite at a higher `ZIndex`, and loses any particle that moves more than one world unit in Z, so use `Point` with `Turbulence = 0` and an XY `Gravity`. Sizes, speeds and gravity are in the camera's world units (pixels under `TargetPixels`) and +Y is down. The 2D sprites recipe links it. Docs only; a planned change adds the Mode2D layer order. **Consumer action:** none; for an effect that must sit between sprites, keep your own sprite entities until it lands.

## 0.104.2

### Arcodiant.Empyrean.Ui

- **Docs: `Widget.Size` now says what overrides it.** `Anchor.Stretch` discards `Size` and a
  positive `Flex` adds a share of a stack's leftover space to it; the `Size` doc comment, the guide's
  gotchas and the retained-widgets layout notes now say so, and `Size` restates that setting it after
  `Add` updates the live entity (it always did). No behaviour change.
  - **What to update:** nothing. If a widget renders at the wrong size, check for `Anchor.Stretch` or
    `Flex` before suspecting `Size`.

## 0.104.1

### Arcodiant.Empyrean.Input

- **New: the bindings file can mark a mode text-input-allowed and bind to `TextInput`.** A
  `"modes"` entry may be `{ "name": "Shortcuts", "textInputAllowed": true }` (a bare string still
  means `false`), passed to `RegisterMode`; `"mode": "TextInput"` on an action or axis resolves to
  `ModeId.TextInput`, as `"Global"` does. Declaring `TextInput` in `"modes"` is a no-op.

### Arcodiant.Empyrean.Ui

- **Fixed: a `TextField` shown and focused in one update no longer drops a key typed on the next frame.** The text gate now reads the live `Visible` state of the field and its ancestors, as `Focus`
  does, instead of layout's per-frame stamp. A field hidden in the same frame still ignores typing.
  Nothing to update unless your code worked around the lag.
- **Fixed: `TextField` caret, selection and click-to-caret positions now include kerning.** With a
  kerned font (a TTF `Font`) they summed glyph advances only, so they could sit off the drawn glyphs;
  they now equal `font.Measure` prefixes. Unkerned fonts, including the built-in bitmap font, are unchanged.
  - **What to update:** nothing.
- **Added: `TextField` word-wise editing.** Ctrl+Left / Right move by word (Ctrl+Shift extends the
  selection), Ctrl+Backspace / Ctrl+Delete delete to the previous / next word boundary (or the selection),
  and a double-click selects the word under the pointer. Ctrl+Right lands at the end of the next word.
  - **What to update:** nothing; no public API changed.
- **Added: multi-line `TextField`.** `TextField.Multiline` (default `false`) keeps
  `'\n'` in `Text`, soft-wraps at the field's width by a wrapped `Label`'s rules, measures one line per drawn
  line clamped to the new `MinLines` (default 1) and `MaxLines` (0 = unbounded), and past the maximum
  scrolls vertically to keep the caret in view; the wheel over an overflowing field scrolls it ahead of an
  enclosing `ScrollView`. The new `SubmitKey` enum and `TextField.SubmitKey` choose the submitting Enter:
  `Enter` (Shift+Enter breaks a line, the default), `CtrlEnter` (Enter breaks) or `None` (Enter always
  breaks). Up / Down, Home / End, Ctrl+Home / Ctrl+End, Page Up / Page Down, click and drag work by drawn
  line; a paste keeps line breaks (`\r\n` and `\r` become `'\n'`, tabs are dropped); a line break counts as one
  element toward `MaxLength` and is not offered to `Filter`. `TextFieldSpec` gains `Multiline`,
  `MaxLines`, `MinLines` and `SubmitKey`. A multi-line field re-breaks its lines and builds one string
  per line once per edit or width change; a steady field allocates nothing per frame. It follows the UI
  scale factor (0.104.0) as a single-line field does: padding, line height, text size, caret width, wrap
  width, growth, scroll, the wheel step and pointer hit-tests are all scaled, and a double-click (here
  and in a single-line field) picks the word under the scaled pointer.
  - **What to update:** nothing for a single-line field, which is unchanged. To take multi-line input,
    set `Multiline = true` and a `MaxLines`, and pick a `SubmitKey`.

## 0.104.0

### Arcodiant.Empyrean.Graphics

- **New: `IScreenPrimitives.DrawSprite(rect, texture, color, uv, slice, float cornerScale)`.** A nine-slice draw whose corners and edge thicknesses are drawn at `cornerScale` times their texture size (destination insets only; UVs unchanged), so a UI scale factor can scale skins. At a whole-number scale with a nearest sampler the corners are an exact upscale. A scale that is not finite or not above 0 throws `ArgumentOutOfRangeException`. The overload without the scale is unchanged (scale 1). Additive: a custom `IScreenPrimitives` keeps compiling (the default implementation ignores the scale); override it to scale. **Consumer action:** none.
- **New: `IWindow.ContentScale` and `IWindow.ContentScaleChanged`.** `(float X, float Y) ContentScale` is the content scale (DPI scale) of the monitor the window is on, per axis (`1` = 100%, `2` = a typical HiDPI display), read from GLFW at window creation and `(1, 1)` before the window exists. `event Action? ContentScaleChanged` is raised after it changes (the window moved to another monitor, or the display scale changed); it is not raised for the initial value. Read-only, and a hint only: nothing in the engine applies it, a game uses it to choose a first-run UI scale. Both are default interface members (`(1, 1)` and an event that never fires), so an existing `IWindow` implementation keeps compiling. **Consumer action:** none.
- **Docs: glyph atlas budget.** The HUD text recipe and the immediate-drawing guide now state the per-face glyph atlas budget: one R8 atlas per `FontFace` shared by all sizes, 512² doubling to a 4096² cap (16 MiB GPU plus a CPU copy), glyphs keyed by `round(baseSize × scale)`, nothing ever removed, and at the cap a glyph is skipped with an Error log (no exception). Measured: about 80 consecutive whole sizes of printable ASCII fit in a wide face. Also the one-`Font`-plus-`Scale` idiom and `IFont.HasGlyph`. Docs only: no release or trim API (that is decided with the UI scale factor). **Consumer action:** none; load one `Font` per face and scale it instead of loading a `Font` per size.

### Arcodiant.Empyrean.Ui

- **Added: UI scale factor.** `IUiService.Scale` multiplies every authored length in the
  window's retained UI. Read the new *UI scale factor* guide first. **What to update:**
  - *Set it.* The setter snaps down to 0.25, minimum 0.25, no maximum, below 1 allowed; the getter
    returns the applied value; a change applies on the next layout pass. The engine never derives it:
    the game sets it at a settings commit or after a resize settles. A first-run default can come from
    `IWindowService.Primary.ContentScale` (Graphics). Surface-tagged roots stay at 1.
  - *Remove your own multiplier from retained lengths.* The factor now scales `Size`, `Offset`,
    `Padding`, `Spacing`, the defaults (scrollbar width 8, thumb minimum 16, `Button` padding 8,
    `TextField` padding 6, caret 1, `Slider.HandleWidth` 12, `Slider` 160 x 20, `ProgressBar` 160 x 8),
    text `Scale`, nine-slice corners, `ScrollView.WheelStep` and the gamepad scroll speed. A multiplier of
    your own on these (a `UiMetrics` helper, a hand-scaled `ScrollbarWidth` or `WheelStep`) now scales
    twice.
  - *Keep your multiplier on immediate draws.* Every immediate `IUiService` draw, `DrawSprite` and text
    included, stays in surface pixels; multiply by `ui.Scale` where you want it to follow.
  - *Pixel art.* Stop pre-upscaling skins at load, author at 1x, and set a whole factor: edges snap to
    multiples of N, `PixelArt` skins (corners included) and the bitmap font are an exact xN. In an
    odd-sized window a bottom-right or centred rect can snap a pixel or two past the window edge and is
    clipped. Fractional factors give soft corners.
  - *The factor does not fit a screen to its window.* A scaled screen taller than the window clips: size
    it, scroll it, or cap the steps you offer.
  - `ScrollView.ScrollOffset` and `ContentExtent` stay in surface pixels; the offset is rescaled when
    the factor changes. The drag threshold (`DragSettings.DragThresholdPixels`) is not scaled.
  - New in Graphics (see its changelog): the nine-slice `DrawSprite` overload with a corner scale and
    `IWindow.ContentScale`.
- **Docs: pixel-art / virtual-resolution UI.** The *Retained widgets* guide now shows how to draw a
  retained UI root to a tagged surface on a fixed-size low-res target (`AddImmediate(..., immediateTag: "pixel")`
  and `ui.Root(sceneId, "pixel")`), with the keyboard, pad and mouse input routes. No API change.

## 0.103.1

### Arcodiant.Empyrean.Audio

- **Observe voice starts and ends: `VoiceStarted` / `VoiceEnded`, a `tag`, `ListenerPose`.** `IAudioService.VoiceStarted` and `VoiceEnded` (`event Action<AudioVoiceStarted>` / `Action<AudioVoiceEnded>`) report every voice once: `PlayOnce`, `PlayOnceAt`, `PlayLoop`, the `PlayMusic` / `PlayMusicLayers` track (one voice per group) and `AudioEmitter` voices. Each carries an `Id` that pairs start with end (it equals `PooledVoice.Sequence`), the `AudioVoice` handle (`Invalid` for `PlayOnce` and music), `Kind`, `Clip`, `Bus`, `Position` (positional voices only), the emitter's `Entity`, the `Tag`, and on an end an `AudioVoiceEndReason` (`Completed`, `Stopped`, `Stolen`). Handlers run on the deferred dispatcher a frame later, never inside the audio update. A refused play, a pause and a loop wrap raise nothing; a recovered emitter loop is a fresh start with `Recovered = true` and a new `Id`. **Tags:** `PlayOnce`, `PlayOnceAt`, `PlayLoop`, `PlayMusic` and `PlayMusicLayers` take a trailing `string? tag = null`; `AudioEmitter.Tag` (scene JSON `"Tag"`) and `AudioClip.Tag` (a per-clip default) set one too, and a per-play or per-emitter tag wins. It arrives unchanged on the start and end and is read once at the start. **Listener pose:** `IAudioService.ListenerPose` reads back the last `SetListener` (`AudioListenerPose`; `null` before the first call, also with no device). **Pool snapshot:** `PooledVoice` gains `Position` and `Entity`, and `IAudioVoicePool.TryGetTag(sequence, out tag)` reads a voice's tag; it is a lookup and not a `PooledVoice` field because a string would make the struct managed and break `stackalloc PooledVoice[n]`. A streamed music track stays out of the snapshot. **Cost:** with no subscriber a play allocates nothing extra (measured: 0 bytes over 100 `PlayOnce` plus a music start and stop); with a subscriber each event allocates two small objects in the dispatcher, about 300 bytes per voice for a start and an end (measured 304); `VoiceState` is larger by a tag, an entity and a position. Disposing raises no ends. See `guides/observing-voices.md`. **Breaking for `IAudioService` implementers:** add the `VoiceStarted` and `VoiceEnded` events, `ListenerPose`, and the trailing `string? tag = null` parameter on the five play methods, the same way `dry` was added; callers compile unchanged. **Breaking for `IAudioVoicePool` implementers:** add `TryGetTag`. **Behaviour change:** `PooledVoice` equality now includes `Position` and `Entity`, so an expected entry built by hand for a `PlayOnceAt` or emitter voice needs them.
- **Music loop points: an intro played once, then a sample-accurate loop region.** A buffered clip can carry a loop region, `[Start, End)` in sample frames at the clip's rate, authored in the file: Ogg `LOOPSTART` / `LOOPLENGTH` comments (`Empyrean.Audio.Vorbis`; `LOOPEND` is accepted as the exclusive end) or a WAV `smpl` chunk's first forward loop. A looping track on such a clip (`PlayMusic(loop: true)`, `PlayLoop`, every layer of `PlayMusicLayers`) plays `[0, End)` once, then repeats `[Start, End)`, wrapping on the sample. `TryGetMusicPosition` follows it: below `Start` during the intro, then in `[Start, End)` after the first wrap, wrapping back to `Start`, not 0. A clip with no region loops whole from frame 0, as before; a non-looping play ignores the region. New: `LoopRegion` (`Start`, `End`, `Length`), `AudioClip.LoopRegion`, `AudioBuffer.LoopRegion` (init-only, so a generated clip takes one: `new AudioBuffer(pcm, format) { LoopRegion = new LoopRegion(start, end) }`) and `IAudioStream.LoopRegion` (a default member). **Behaviour change:** a region that is empty or reversed, or ends past the clip's length, now throws `InvalidDataException` from `IAudioClips.Load` (and `ArgumentException` from `Create`), naming the clip and the values; `Load(streaming: true)` of a file that declares a region throws `InvalidOperationException`, since streamed clips do not loop a region. `PlayMusicLayers` throws `ArgumentException` when the layers carry different regions. **Breaking for `IAudioBackend` implementers:** `UploadClip` must make looping sources repeat `AudioBuffer.LoopRegion` when set, or throw `NotSupportedException`, never loop the whole clip; a silent backend can ignore it. **Breaking for `IAudioDecoder` implementers:** none; set `LoopRegion` on the `AudioBuffer` you return to carry one. See `recipes/music-loop-points.md`.

### Arcodiant.Empyrean.Audio.OpenAL

- **Loop regions on buffered clips.** `UploadClip` sets `AL_LOOP_POINTS_SOFT` (the `AL_SOFT_loop_points` buffer property) from `AudioBuffer.LoopRegion`, before any source queues the buffer, so the device mixer wraps every looping source of the clip on the sample: `[0, End)` once, then `[Start, End)`. `GetSampleOffset` reads inside the region after the first wrap. The bundled OpenAL Soft has the extension; on a library without it, uploading a clip that carries a region throws `NotSupportedException` instead of looping the whole clip. A clip with no region uploads as before.

### Arcodiant.Empyrean.Audio.Vorbis

- **Reads loop points from the Ogg comment header.** `LOOPSTART` and `LOOPLENGTH` (and `LOOPEND`, the exclusive end frame) become the clip's `AudioClip.LoopRegion`, in sample frames at the file's rate. A looping buffered clip plays the intro once, then repeats the region on the sample. A missing `LOOPSTART` is 0; with only `LOOPSTART` the region runs to the end of the file; `LOOPLENGTH` and `LOOPEND` that disagree, or a value that is not a whole non-negative frame count, fail the load with `InvalidDataException`. **What to update:** author the comments in the Ogg (see the Audio package's `recipes/music-loop-points.md`) and load the track buffered; a `streaming: true` load of a file with these comments now throws. A file with none of them loads exactly as before.

_History starts at 0.16.0 — this release introduced no consumer-facing changes to this package.
See AGENTS.md for the current surface._

## 0.103.0

### Arcodiant.Empyrean.Animation

- **New: 2D sprite-sheet animation.** `SpriteAnimator` plays named clips
  from a `*.sprites.json` clip set (`SpriteClipSet`, Empyrean.Geometry) and writes the shown frame's
  cell into the entity's `MeshInstance.AtlasRect` each frame, ahead of the render pipeline system.
  `AddEmpyreanAnimation()` is all the wire-up. The rect is the one `TextureAtlas.FromGrid` gives for
  the cell: row-major from the top-left of the sheet, positive height. Author it in a scene:
  `"SpriteAnimator": { "Clips": "sprites/hero.sprites.json", "Clip": "idle", "Clock": "Fixed" }`.
  Fields may come in any order. Without `Clip`, the set's first clip in file order plays. A `Clip` not
  in the set, or a `Clip` without `Clips`, fails the scene load and names the entity, the clip and the
  file. `Speed` (1), `Playing` (true) and `Clock` (`SpriteClock.Default`) keep their defaults when
  absent. The guide's *2D sprite animation* section and `recipes/sprite-animation.md` walk through it.
  - **What to update:** nothing breaks; this is new API. A game with its own frame cursor, clip JSON
    and event dispatch can move its clips into a `*.sprites.json`, delete the cursor, set
    `TimeOptions.FixedDeltaTime` and `SpriteAnimationOptions.DefaultClock = SpriteClock.Fixed` to keep
    its tick-driven frames, and drop any negative-height `AtlasRect` workaround for animated sprites:
    the animator owns `AtlasRect`. Sheets are authored upright; Mode2D quads sample
    textures top-left-origin, so a sheet you flipped cell by cell as a workaround must be
    un-flipped.
  - **Clocks.** `Variable` advances by `DeltaTime x Speed` in `Update`; `Fixed` by
    `FixedDeltaTime x Speed` once per fixed step, so frame choice is identical at any render rate;
    `Manual` never moves on its own. `Default` uses `SpriteAnimationOptions.DefaultClock` (`Variable`
    unless you `Configure<SpriteAnimationOptions>`). The clock is per animator, with no per-scene
    default. Pause freezes both timed clocks, and `Playing = false` freezes them while the frame is
    still written. A frame shows once elapsed time is within 1 microsecond of its start, so 60 Hz
    ticks hit 100 ms boundaries exactly on tick 6.
  - **Playing clips.** `Play(name, keepPosition: false)` does nothing when `name` is already playing,
    even for a finished `Once` clip: call `Restart()` to replay it. A different clip starts at frame 0
    or, with `keepPosition`, at the same normalised position. An unknown name throws
    `KeyNotFoundException` naming the file; `Play` or `Restart` with no `Clips` throws
    `InvalidOperationException`. Setting `Clip` is `Play`. Assigning a different `Clips` starts its
    first clip. Read `Frame`, `Time` and `HasCompleted` for the playback state. Take the component
    by `ref`; `Play` on a copy changes nothing.
  - **Stepping from code.** `ISpriteAnimation` is injectable. `Step(entity, seconds)` advances by
    `seconds x Speed` on any clock, also while `Playing` is false, and raises the frame events it
    crosses. `SetFrame(entity, frame)` seeks and raises nothing; the frame shows at the next `Update`.
    Both throw `InvalidOperationException` for an entity with no `SpriteAnimator` or no `Clips`;
    `SetFrame` throws `ArgumentOutOfRangeException` for a frame outside the clip.
  - **Ordering.** A system of yours that calls `Play`, `Step` or `SetFrame` in its own `Update` must
    run before the sprite system to show the change on the same frame:
    `services.AddInitDependency<ISpriteAnimation, MySystem>()`. Calls from `FixedUpdate` need nothing.
  - **Missing `MeshInstance`.** An animator on an entity without one keeps its clock and events
    running, logs one warning per entity and skips the rect write.
  - **Allocation audit.** Sprite playback allocates nothing per frame in steady state: struct scene
    queries, one entries buffer grown to the longest play sequence, and event raising skipped when
    nothing subscribes. The only allocation is the first missing-`MeshInstance` warning per entity.
- **New: tick-timed sprite clips.** A clip authored with `frameTicks` /
  `ticks` (whole fixed steps; see the Geometry changelog) counts in fixed steps rather than seconds.
  On the `Fixed` clock it advances `Speed` ticks per fixed step, so at `Speed` 1 each frame holds
  exactly its tick count at any `FixedDeltaTime`, with no drift, and still does if the fixed step
  changes at runtime. On `Variable`, and through `ISpriteAnimation.Step(entity, seconds)`, seconds
  become ticks at the live `FixedDeltaTime`; a step within 1e-4 of a whole number of ticks counts as
  exactly that many, so `Step(entity, 1.0 / 60)` at a 60 Hz fixed step is one tick. For such a clip
  `SpriteAnimator.Time` is in ticks. `Play(name, keepPosition: true)` carries the normalised position
  between a millisecond clip and a tick clip as between any two clips.
  - **What to update:** nothing; millisecond clips play exactly as before. A game that steps its
    animators once per simulation tick and authored "N ticks a frame" can write `frameTicks: N`
    instead of an approximate millisecond duration.
- **New: `ISpriteClipSetLoader`.** `AddEmpyreanAnimation` registers it. `Load(ContentPath)`
  parses a `*.sprites.json` once per path and shares the result. It is a residency participant, so a
  clip set loaded in a holder is released with it. A missing file throws `FileNotFoundException`, and
  a malformed one throws `FormatException`; both name the path. Any `SpriteClipSet` field in scene JSON
  resolves through it from a content-path string.
  - **What to update:** nothing; this is new API.
- **New: `AnimationEventRaised.Frame`.** Frame events authored in a `*.sprites.json` are
  raised through the same `AnimationEvents.On(name, handler)` as skeletal events. For a sprite event
  `Frame` is the index of the frame entered, `Clip.Name` is the sprite clip's name and `Entity` the
  sprite. It is null for skeletal events. A frame's events fire each time playback enters it: on every
  loop, both PingPong directions and in reverse. A held frame (a finished `Once`, `Speed` 0) fires
  nothing further. Starting a clip fires its first frame's events once. A step longer than a cycle
  fires one cycle's worth. Delivery is deferred to the next `AfterServiceUpdate`, as for skeletal
  events, so it is one frame late and the tick a handler observes is the delivery tick.
  - **What to update:** nothing breaks. A handler shared by skeletal and sprite events can tell them
    apart by `Frame is null`.

### Arcodiant.Empyrean.Geometry

- **New: sprite clip sets and the `*.sprites.json` format.** `SpriteClipSet`
  holds named clips over a sprite sheet cut into a `Columns` x `Rows` grid of cells (row-major from
  the top-left of the image on disk): `Clips` by name, `ClipsInOrder` in file order, and
  `TryGetClip`. Each `SpriteClip` has a `Name`, a `SpritePlayMode` (`Loop`, `Once`, `PingPong`),
  `Frames`, a one-pass `Duration` in seconds, an O(1) `FrameStart(i)`, and a bone-less `Timeline`
  `AnimationClip` that identifies it in raised events. A `SpriteFrame(Cell, Duration, Events)` carries
  its duration in seconds and its frame events, each with `Time` set to the frame's normalised start.
  `SpriteClipSet.Parse(json, sourceName)` reads the JSON format: a required `grid { columns, rows }`
  and `clips` mapping a name to `{ mode?, frameMs?, frames }`, where a frame is a bare cell or
  `{ cell, ms?, events? }` and an event is a bare name or `{ name, string?, float? }`. Durations are
  milliseconds (fractions allowed; `frameMs` defaults to 100). Comments and trailing commas are
  allowed; a bad grid, a cell outside the grid, an empty clip, a non-positive duration, an unknown
  `mode`, a duplicate clip, a nameless event or an unknown property throws `FormatException` naming
  the source, the clip and the field. Both classes also have public constructors for building clips
  in code. **What to update:** nothing; additive. Playback is in Empyrean.Animation.
- **New: sprite clip durations in fixed-step ticks.** A clip may give
  `frameTicks` instead of `frameMs`, and a frame `ticks` instead of `ms`, each a positive whole
  number. Such a clip is `SpriteClip.IsTickTimed`; its frames carry `SpriteFrame.Ticks`, and its
  `Duration`, `FrameStart` and frame `Duration`s are in ticks, not seconds. Build one in code with
  `SpriteFrame.FromTicks(cell, ticks, events?)` (or `new SpriteFrame(cell, 0, events) { Ticks = n }`;
  the `SpriteClip` constructor sets each tick frame's `Duration` to its tick count). A clip is timed
  all in milliseconds or all in ticks: `ms` with `ticks`, `frameMs` with `frameTicks`, a millisecond
  frame in a tick clip, or a tick count that is not a positive whole number throws `FormatException`
  (`ArgumentException` from the constructor). **What to update:** nothing; additive. A millisecond
  clip parses and behaves exactly as before, with `Ticks` 0 and `IsTickTimed` false.

## 0.102.1

### Arcodiant.Empyrean

- **New: `SortOrigin2D`, the per-entity input to Mode2D Y-sorting.** An optional
  component: `OffsetY` is added to the entity's world Y for sorting only (a tree sorts by its trunk base,
  not its origin), and `LayerOnly = true` takes the entity out of the Y order, in front of its whole
  ZIndex layer. Nothing reads it unless a Mode2D camera sets `Camera.YSort` (Empyrean.Graphics). Scene
  JSON: `"SortOrigin2D": { "offsetY": 12 }`.
- **New: `Transform2D.MinZIndex` / `MaxZIndex` (-4096 / 4096).** The usable range of the *effective*
  ZIndex (the entity's plus every `Transform2D` ancestor's), now documented on `ZIndex`. Behaviour is
  unchanged: a sum beyond it already left the depth range and was clipped. **Consumer action:** none,
  unless a deep hierarchy sums ZIndex past ±4096.

### Arcodiant.Empyrean.Graphics

- **Docs: 2D discoverability.** The 2D sprites recipe ends with a "2D games" section naming the five `Render2D.*` samples (Sprites, SpriteAnimation, Parallax, TileMap, PixelArt) and what each shows, with their draw cost and a link to the draw-cost guide; the AGENTS.md recipe row points at it. **Consumer action:** none to your code; start a 2D game from the nearest sample, use `TileMapLayer` rather than a sprite per tile, and keep the summed `ZIndex` within `Transform2D.MinZIndex`..`MaxZIndex`.
- **New: `TileMapLayer`, a Mode2D tile grid drawn in one draw per layer.** A component
  holding a fixed grid of tile indices (`TileMapCells`, packed 16-bit `TileCell` values: index 0–16382 plus
  flip-X / flip-Y bits, `TileCell.Empty` = `0xFFFF` = `-1` in JSON) over a `TileSet` (indexed atlas rects:
  `FromGrid`, `FromTileSize`, `FromAtlas`) and one `Material`. It draws as one instanced draw per layer per
  Mode2D camera, whatever its cell count, with no per-cell entity; empty cells draw nothing. It is placed by
  its `Transform2D` (the position is cell (0, 0)'s top-left corner; scale and rotation apply to the grid),
  orders against sprites and other layers by `ZIndex` through depth in the opaque / alpha-tested bucket,
  and under `Camera.YSort` draws as one item at its ZIndex, in front of that ZIndex's Y-sorted sprites.
  Cells sample exactly as a `PrimitiveMesh.Quad` sprite with the same `AtlasRect`. `TileMapCells.Set` /
  `SetRun` / `Fill` edit cells; the renderer re-resolves only the changed cells on the next frame, with no
  allocation. Optional `Visible`, `Tint` and `RenderLayerMask`. Scene JSON: `"TileMapLayer": { "Material",
  "Atlas": { "TileSize": [w, h] } | { "Columns", "Rows" }, "Width", "Height", "CellSize", "Cells": [...] }`;
  a wrong-length `Cells` array or an out-of-atlas index logs one error and leaves those cells empty.
  A blended material is excluded (logged once, not drawn). **Consumer action:** replace a one-sprite-per-tile
  grid, or a hand-built streaming mesh, with a `TileMapLayer`; keep sprites for tiles that need their own
  entity. See `recipes/2d-sprites.md` (Tile maps).
- **New: Y-sorted draw order within a Mode2D ZIndex layer — `Camera.YSort`.** Off by
  default, and off draws exactly as before. On, a Mode2D camera orders draws of equal effective `ZIndex` by
  world Y, greater Y (lower on screen) in front; ZIndex still orders layers first. Add `SortOrigin2D`
  (core package) to sort an entity by its feet (`OffsetY`) or to keep it in front of its whole layer
  (`LayerOnly`, for an overhead tile layer). Ties break by X, then entity id, so equal keys keep their
  order every frame. It holds for opaque, alpha-tested and blended materials and **between** them: the
  sort Y is folded into each draw's depth as a fraction of one ZIndex step (2047 bins over the view plus
  one view above and below; beyond that it clamps), and each bucket is also sorted exactly. Sorting uses
  the unsnapped position, so `SnapSprites` never reorders. Limits: in the back-most layer (effective
  ZIndex -4096) the Y order holds within opaque and within blended draws but not across them; sprites
  under one bin apart (about 0.15% of the view height) order exactly within a bucket but only by draw
  order across buckets. **Consumer action:** to Y-sort, set `YSort = true` on the world's Mode2D camera
  and drop any per-frame `ZIndex = (int)y` writes; keep a separate ZIndex per layer (ground, actors,
  overhead). Cost: per draw per frame one component lookup and a sort of each bucket with a cached
  comparer; no allocation in steady state (the per-draw depth array grows to the high-water mark).
- **Docs: scripted camera moves for a Mode2D camera.** `recipes/2d-sprites.md` has a
  new "Scripted camera moves" section, and the Graphics `AGENTS.md` camera gotcha points to it. It covers
  what `CameraBlend` / `CameraShake` do on a Mode2D camera (below), that their tween runs on the
  **scaled clock** (so they freeze under a `SimulationRuns => false` stage), and the route for a move that
  must hold gameplay: tween `Transform2D.Position` with `ITweenService` and `UnscaledTime: true`.
- **Changed: Mode2D textured quads now sample top-left-origin.** A
  `PrimitiveMesh.Quad` drawn with `Mode = RenderMode.Mode2D` puts its texture's top row
  (`AtlasRect.Origin.Y`) at the top of the sprite on screen, as `UvRect` and the 2d-sprites recipe
  always documented. Before, it drew upside down. **Consumer action:** drop any negative-height
  `UvRect` workaround (`new UvRect(u, v + h, w, -h)` → `new UvRect(u, v, w, h)`) and un-flip any art
  you stored upside down to compensate, or it will now draw upside down. Applies to `UvRect.Whole`
  and to sub-rect atlas cells alike, and to a render target or fog texture shown on a Mode2D quad.
  Unchanged: `Mode3D` quads, the quad's own UVs (`PrimitiveMeshData.Quad()`), particles, and **custom
  meshes** in Mode2D, which keep the UVs you authored (a mesh you built from `PrimitiveMeshData.Quad()`
  counts as custom; use `GetPrimitiveMesh(PrimitiveMesh.Quad)`).
- **Fixed: `CameraBlend` and `CameraShake` work on a Mode2D camera.** They used to attach a
  `Transform3D` when added (`[RequiresComponent<Transform3D>]`), which a Mode2D camera posed by
  `Transform2D` does not want: the stray `Transform3D` either took over the pose silently or tripped
  the "both Transform2D and Transform3D" check. They no longer attach anything on add. The controller
  service attaches the right transform on the first update, by `Camera.Mode`: `Transform2D` for a
  Mode2D camera, `Transform3D` for anything else (default values, so Mode3D behaviour is unchanged).
  On a Mode2D camera a blend lerps `Transform2D.Position` (X and Y; the target Z is ignored) and turns
  `Rotation` to the target orientation's rotation about Z; a shake offsets X and Y and wobbles
  `Rotation`. `OnComplete` fires as in 3D. A camera that already has the wrong kind of transform (a
  Mode2D camera with a `Transform3D`, or a Mode3D camera with a `Transform2D`) now makes the update
  throw an `InvalidOperationException` naming the component, entity, camera mode and conflicting
  transform. **What to update:** code that read `Transform3D` straight after adding a
  `CameraBlend`/`CameraShake` to a camera with none must add the `Transform3D` itself or wait for the
  first update.

## 0.102.0

### Arcodiant.Empyrean

- **New package — `Arcodiant.Empyrean.Ui.Handlers`.** The opt-in built-in UI action handlers: `OpenScreen`, `CloseScreen`, `Quit` and `PlaySound` handler components, so a menu flow is wired in scene JSON with no game code. Reference it and call `services.AddEmpyreanUiHandlers()` after `AddEmpyreanUi()`; it pulls `Arcodiant.Empyrean.Ui` and `Arcodiant.Empyrean.Audio` (the abstraction; `PlaySound` no-ops with a warning when no audio service is registered). Leave it out and the bare component names cannot collide with your own types.

### Arcodiant.Empyrean.Ui

- **Added: UI actions, behaviour as scene content.** A button, slider or text field
  can name an action instead of carrying a delegate, an action entity in the scene says what happens,
  and a code-declared global action is the fallback. Read the new *UI actions* guide first.
  - *Widgets fire names.* `ButtonSpec.OnClick`, `SliderSpec.OnValueChanged` (`float` payload),
    `TextFieldSpec.OnValueChanged` and `OnSubmit` (`string` payload) name an action in content. They
    set new `string?` properties on the handles: `Button.ClickAction`, `Slider.ValueChangedAction`,
    `TextField.ChangedAction` / `SubmitAction` and `Popup.DismissedAction` (code-only). A delegate and
    an action name on one event both fire, the delegate first.
  - *Actions are entities.* An entity with the new `UiAction { Name }` component plus handler
    components is a named action, registered when its scene commits and removed with its entity.
    Register a handler component's behaviour with `services.AddUiActionHandler<TComponent, THandler>(priority)`;
    `THandler` is a singleton implementing `IUiActionHandler<TComponent>` or
    `IUiActionHandler<TComponent, TPayload>`, and optionally `IUiActionHandlerValidation<TComponent>`
    to fail the load on bad authored data. Handlers run lowest priority first (a component
    implementing `IHasHandlerPriority` sets it per instance; ties go by component type name) over a
    snapshot, so a handler that clears its own scene doesn't stop the rest, and one that throws is logged.
  - *Global fallback.* `services.AddUiAction(name)` / `AddUiAction<TPayload>(name)` declare a
    game-wide action and `IUiActions.On` / `On<TPayload>` subscribe to it. It runs only when the firing
    widget's scene has no action of that name: a scene action shadows a global one, and a scene action
    can't be observed through `IUiActions`. `UiActionEvent` carries the name, scene, source entity,
    key, widget and payload (`Value<T>()`, `TryValue<T>`) and has a public constructor.
  - *Mistakes fail the load.* The scene load fails, naming the entity, field, action and scene, when a
    spec names an action that is neither a `UiAction` in that scene (this commit or an earlier one) nor
    a global declaration, or whose payload the event can't supply; and for a nameless or duplicate
    `UiAction`, one with no registered handler component, handlers requiring different payloads, or a
    failed validation. A failed load registers none of that commit's actions. A name set from code is
    resolved when it fires and an unknown one is a logged no-op. Duplicate `AddUiAction` or
    `AddUiActionHandler` registrations throw while the service collection is built.
  - *Screen flow.* `IScreenFlow` is a screen stack over scene activation: `Open(sceneId, ScreenMode, path)`
    pushes a scene as an `Overlay` (the screen below stays visible) or a `Replace` (the screen below is
    hidden until this one closes), loading a missing scene from `path`; `Close()` / `Close(sceneId)`
    pop screens and re-show what a `Replace` hid. `Top`, `Screens` and `Changed` report the stack, and
    the new top takes keyboard focus. `services.AddStartScreen(sceneId, path)` opens a screen at
    startup. `IUiInput` gains `FocusScene(sceneId, preferred)` to hand focus to a scene's UI at the next
    update. `IScreenFlow` is registered by `AddEmpyreanUi()`.
  - **What to update:** nothing is required. A game that already has a component named `UiAction` must
    rename or alias it. Don't drive one scene with both `IScreenFlow` and `IGameModeStack`'s scene
    activation: each undoes the other. For ready-made `OpenScreen` / `CloseScreen` / `Quit` /
    `PlaySound` handlers reference `Arcodiant.Empyrean.Ui.Handlers`. **Allocation:** a fire allocates
    the `UiActionEvent` payload box (a `float`), a string for a text event and one deferred-dispatch
    closure; UI events are user-paced, so this is accepted, and nothing allocates when no action name
    is set.

### Arcodiant.Empyrean.Ui.Handlers

- **New package** — `Arcodiant.Empyrean.Ui.Handlers`: the opt-in built-in UI action
  handlers, so a menu flow needs no game code. `services.AddEmpyreanUiHandlers()` (after
  `AddEmpyreanUi()`) registers four handler components for `UiAction` entities: `OpenScreen { Scene,
  Path?, Mode }` (opens a screen through `IScreenFlow`), `CloseScreen { Scene? }` (closes that screen,
  or the firing widget's own screen), `Quit` (`IGameLifecycle.RequestStop`) and `PlaySound { Clip,
  Volume?, Bus? }` (plays a clip once; with no audio registered it logs one warning and does
  nothing). All four take an optional per-instance `Priority`. **What to update:** nothing, unless
  you already have your own types named `OpenScreen`, `CloseScreen`, `Quit` or `PlaySound`: leave
  this package out of your game and they can't collide.

## 0.101.0

### Arcodiant.Empyrean.Graphics

- **Fixed: cursor to world through the pixel view is right with `smoothScroll: true`.**
  New **`IPixelView.WindowToWorld2D(camera, windowPoint, out inside)`** returns the Mode2D world point
  under a window point, whether or not the view has the smooth-scroll margin. Composing
  `ScreenToWorldPoint2D(camera, WindowToVirtual(p), VirtualSize)` was up to a pixel off with the margin
  (the camera sees 322×182, `VirtualSize` is 320×180); use the new call instead. `VirtualSize`, `Scale` and
  `DestinationRect` are unchanged. A camera that snaps without smooth scroll maps through the snapped
  position it is drawn at. `IPixelView` gained a member, so a hand-written implementation (a test fake)
  must add it.
- **New: Mode2D pixel snapping — `Camera2DProjection.SnapCamera`, `SnapSprites` and `SmoothScroll`.** All default `false`, so nothing changes unless you opt in. `SnapCamera` rounds the
  camera's view translation to whole pixels of the target it draws into; `SnapSprites` rounds each
  Mode2D sprite so the min corner of its world bounds lands on a whole pixel. Rounding is at draw time
  on the GPU copy only: `Transform2D`, `WorldTransform` and the camera's transform keep their
  fractions. Per camera, no per-entity opt-out; a rotated or fractionally scaled sprite has only its
  translation snapped. Pixels are the stage's target pixels, so it works drawn straight to the window
  and through the pixel view. Update: replace game-side rounding of camera and sprite positions with
  these flags. See `recipes/pixel-art.md` step 4.
- **New: smooth sub-pixel scroll for the pixel view.** `RenderPipelinePresets.PixelView(w, h,
  barColour?, smoothScroll: true)` gives the virtual target a one-pixel margin on every side (322×182
  for 320×180), and a snapped camera with `SmoothScroll = true` slides the presented image by its
  leftover fraction in whole window pixels. `IPixelView` keeps reporting the 320×180 size. A
  `TargetPixels` camera sees the margin too. A hand-composed `PixelViewPresentStage` takes
  `Margin = 1` on an input two pixels larger.
- **New: the pixel view — a fixed virtual resolution, integer-scaled and letterboxed.**
  `services.UseRenderPipeline(RenderPipelinePresets.PixelView(320, 180, barColour?))` renders the scene
  into a 320×180 target and presents it at `N = max(1, floor(min(winW / 320, winH / 180)))`, centred,
  point-sampled, with solid bars; N and the bars follow every resize and `IDisplayService.Apply`. The
  preset is LDR and single-sampled, and the overlay still draws in window pixels after the present.
  A window smaller than the virtual size shows it at N = 1, cropped evenly, with a one-time warning.
  The pieces are public too: **`PixelViewPresentStage(output, input, barColour)`** (compose it after
  your own tonemap, with `InputIsDisplayEncoded = true` for the built-in tonemap's output),
  **`PixelViewLayout.Compute(virtualSize, outputSize)`** (scale + destination rect, and the mapping),
  and **`IPixelView`** from DI (`IsActive`, `VirtualSize`, `Scale`, `DestinationRect`, `Layout`,
  `WindowToVirtual(point, out inside)`, `VirtualToWindow(point)`). See `recipes/pixel-art.md`.
- **New: `RenderPipelineBuilder.DeclareTexture(format, width, height, out id, …)`, a fixed-size
  pipeline-owned texture.** Created once at that size and kept across window resizes; a stage
  writing it renders at its size. The window-sized overloads are unchanged.
- **New: `Camera2DProjection.Fit` and `PixelsPerUnit`.** `Fit` defaults to
  `Camera2DFit.WorldHeight`, today's behaviour, so nothing changes unless you opt in.
  `Camera2DFit.TargetPixels` shows one world unit per `PixelsPerUnit` (default 1) pixels of the target the
  camera renders into — its fixed size when the stage drawing the camera's `RenderTag` writes a
  fixed-size target, the window's otherwise — so a camera in a 320×180 pixel view sees exactly 320 × 180
  world units in any window.

## 0.100.0

### Arcodiant.Empyrean.Graphics

- **New: `MeshInstance.TracesPose`, the per-instance opt-in for tracing a skinned instance in its
  current pose.** A bool, default `false`, so nothing changes unless you set it. It
  acts only on a mesh that draws skinned (bone attributes, not streaming, not compute-backed); on any
  other mesh it is ignored and a warning is logged once per entity and mesh.
- **`MeshInstance.TracesPose` now traces the pose.** An opted-in instance's top-level
  record names its own bottom-level structure, built over its pre-skinned pose and refitted every
  frame inside `AccelerationStructureBuildStage`, so ray hits, traced shadows and AO follow the
  animation. Ray masks are unchanged, and un-flagged instances and rigid meshes trace exactly as
  before. Hit shading (normals, UVs read through the geometry rows) reads the posed buffer too, so
  reflections and GI shade from posed normals. **New option `GraphicsOptions.TracesPoseRebuildInterval`** (default 60;
  config key `Empyrean:Graphics:TracesPoseRebuildInterval`, must be > 0): how many
  refits a posed structure takes before a full rebuild, which bounds the trace-cost drift of refitting.
  Rebuilds are staggered across instances.
- **Posed-skin cost measured, defaults settled.** Posed structures now build with
  `PreferFastBuild` (it refits about twice as fast as `PreferFastTrace` with no measurable trace
  slowdown), and `TracesPoseRebuildInterval` keeps 60, no longer provisional. On an RTX 5070 Ti at
  1440p, ten 25k-triangle opted-in characters cost 0.094 ms of GPU time per frame on average (0.28 ms
  at the 95th percentile) and four 7k-triangle, 62-bone ones 0.044 ms. The Graphics guide's
  ray-tracing section has the per-instance cost by size. Nothing to change in your code.
- **`MeshInstance.TracesPose` now follows morph targets.** An opted-in instance whose
  mesh has morph targets and whose entity has `MorphWeights` is traced with the same weighted deltas
  the raster path applies (positions and normals, before the bone blend), so a blend-shape change
  moves the traced shadows, AO, reflections and GI. Meshes without morphs cost nothing extra. Vertex
  offsets are still not applied. Nothing to change in your code.

## 0.99.3

### Arcodiant.Empyrean.Graphics

- **New: scene-authored HDR environments, warmed off-thread.** A scene file's `Texture`
  field naming a Radiance `.hdr` path (matched case-insensitively) now loads through
  `ITextureLoader.LoadHdrEnvironment` — linear `Rgba16Float`, equirect sampler — instead of the LDR
  `LoadTexture` path, which decoded it wrong. So `"EnvironmentLight": { "Environment": "env/sky.hdr" }`
  authors image-based lighting as content, and the scene warm-up decodes it off the frame thread.
  `ITextureLoader` gains the HDR half of the decode / upload split: `DecodeCpuHdr(ContentPath)` /
  `DecodeCpuHdr(byte[])` return a new `DecodedHdrImage` (`Half[] Pixels`, `Width`, `Height`) and do
  no GPU work; `UploadDecodedHdr(path, image)` uploads it on the frame thread under the key
  `LoadHdrEnvironment(path)` reads, and holds it in the current asset holder the same way.
  **To update:** nothing, unless you implement `ITextureLoader` yourself — add the three members. A
  scene that pointed any other `Texture` field at a `.hdr` (including an `[SrgbTexture]` one) now
  gets a linear `Rgba16Float` texture.

## 0.99.1

### Arcodiant.Empyrean.Graphics

- **Fixed: a `shaderParams` texture whose on-the-spot upload throws no longer stays pending for good.** When `IMaterialLoader.LoadMaterial` uploads a still-queued `shaderParams` texture on the
  spot and that upload throws, the exception still reaches the caller, but the texture is now failed
  instead of left pending: the upload queue does not retry it, a scene that uses it no longer waits
  on it for readiness, and its `IsReady` stays `false`. Using it where a GPU image is needed throws
  `InvalidOperationException` saying the upload failed. **What to update:** nothing.

## 0.99.0

### Arcodiant.Empyrean.Input

- **New: gestures on gamepad buttons.** `GestureBinding(GamepadButton,
  GestureKind)` takes tap / long-press / multi-tap / hold-to-confirm on a pad button with the same
  `GestureTimings`; `GestureBinding.Button` (null for a key gesture); bindings-file form
  `{ "type": "gesture", "button": "A", "kind": "Confirmed" }`. `KeyGestureEvent` gains `Pad`
  (`GamepadButton?`, appended) and `IsPad`, plus `GamepadButton` overloads of its factories;
  `IGestureDetector` gains `IsConfirming(GamepadButton)` / `ConfirmingFraction(GamepadButton)` as
  default members. Pad gestures run on the any-pad aggregate and resolve to the poll; a button held
  at connect starts no gesture. Key call sites are unchanged.
- **New: the gamepad tier.** A standard-layout
  pad binds everywhere a key or mouse binding does. New public API:
  - Enums `GamepadButton` (A, B, X, Y, LeftBumper, RightBumper, Back, Start, Guide, LeftStick,
    RightStick, DPadUp / Right / Down / Left — layout positions, no triggers), `GamepadAxis`,
    `GamepadStick`, `StickComponent`, `GamepadTrigger`, `StickDirection`, `PadFamily` (Generic, Xbox,
    PlayStation, Nintendo), `DeadzoneMode`, `ResponseCurveKind`.
  - Action bindings `GamepadButtonBinding(GamepadButton)`, `GamepadTriggerBinding(GamepadTrigger,
    float threshold = 0.5f)` and `GamepadStickDirectionBinding(GamepadStick, StickDirection, float
    threshold = 0.5f)` (the last two with a 0.05 release hysteresis, `ReleaseThreshold`); axis binding
    `GamepadAxisBinding(GamepadTrigger, AxisShape?)` / `(GamepadStick, StickComponent, AxisShape?)`.
  - `AxisShape(Deadzone, Curve, Invert, Sensitivity, DeadzoneMode)` with `Apply(float)` /
    `Apply(Vector2)`; `ResponseCurve.Linear` / `Quadratic` / `Cubic` / `Custom(ICurve)` /
    `Custom(params CurveKey[])`; `ICurve`.
  - `GamepadInfo(Device, Name, Guid, Family)`, `PadFamilies.Detect(name, guid)`, `IGamepadMappings`.
  - `IInputService`: `ConnectedGamepads`, `GamepadConnected` / `GamepadDisconnected` events,
    `TryGetGamepad`, `SetPadFamilyOverride`, `IsGamepadButtonDown`,
    `WasGamepadButton{Pressed,Released}This{Frame,Tick}`, `GetGamepadAxis`, `GetGamepadStick`,
    `WasGamepadConnectedThisFrame` — all optional `DeviceId device = default` meaning any pad. They
    are default interface members (no pads), so an existing `IInputService` test double still
    compiles.
  - `RawInputKind.GamepadButton` / `GamepadAxis`; `RawInputEvent` gains `GamepadButton`,
    `GamepadAxis`, `Value`, `DeviceName`, `DeviceGuid`, `PadFamily` and the factories
    `GamepadConnectedEvent`, `GamepadButtonEvent`, `GamepadAxisEvent`.
  - `SyntheticInputSource.PushGamepadConnected` / `PushGamepadButton` / `PushGamepadAxis` /
    `PushGamepadStick`.
  - Bindings file types `gamepadButton`, `gamepadTrigger`, `gamepadStick` and `gamepadAxis` (with an
    optional `shape` object); they round-trip through saved overrides.
  - `BindingDisplayFormatter` names pad bindings ("A", "LB", "RT", "LS Up") and gains a virtual
    `Format(GamepadButton)`.

  Behaviour: a pad connected with a button held seeds it as held with no press edge, at both the raw
  and the action layer; a disconnect releases what the pad held, with release edges; pad edges are
  per poll. See the new gamepad recipe. **To update:** nothing for keyboard /
  mouse games.
- **Changed: a bad entry in the default bindings file now names its action or axis.** The error
  reads "Action 'jump' in 'input/bindings.json' has an invalid binding at index 1: …" instead of
  "… is not valid JSON: …". **To update:** a test matching the old "not valid JSON" text for a bad
  *binding entry* should match the new text; malformed JSON still says "not valid JSON".
- **Breaking: `RawInputEvent` is no longer an unmanaged struct** (it carries the pad name and GUID
  strings), so `stackalloc RawInputEvent[n]` no longer compiles. **To update:** drain into a reused
  `RawInputEvent[]` instead.
- **Breaking: input recordings are format version 2.** `InputPlaybackSource` refuses a version-1
  recording with a "Re-record" message. **To update:** re-record.
- **New: rebinding with a pad.**
  - `CaptureFilter` gains `AcceptGamepadButtons` and `AcceptGamepadAxes` (both default `false`, so
    existing prompts are unchanged). `CaptureNext(filter, ct)` then returns a `GamepadButtonBinding`,
    or, for a trigger or stick pushed past half travel and let go, a `GamepadTriggerBinding` /
    `GamepadStickDirectionBinding` (threshold 0.5).
  - New `IInputRebinder.CaptureNext(AxisId, CaptureFilter, CancellationToken)`: a trigger or stick
    comes back whole as a `GamepadAxisBinding` (the stick's X or Y), keeping the `AxisShape` of the
    axis's existing pad binding. Throws `ArgumentException` for an axis not loaded from the bindings
    file.
  - A stick resting in its deadzone never captures, and a control already deflected when the capture
    starts must come back first.
  - `CheckConflicts` reports two actions on one pad button, one trigger (any thresholds) or one stick
    direction. `SaveOverrides` compares pad bindings by value, so a pad binding rebound to an equal
    default (a custom curve compared by its keys) is not saved as an override.
  - New `BindingDeviceKinds`: `binding.GetDeviceKind()` (for `IActionBinding` and `IAxisBinding`),
    `bindings.OfDeviceKind(kind)` on a binding list, and `IInputBindingService.GetBindings(action or
    axis, DeviceKind)` extensions, for a keyboard column and a pad column on a Controls screen. The
    filters allocate a list per call.

  **To update:** nothing. A Controls screen that wants pad rebinding sets the two new filter flags,
  and uses the `AxisId` overload for an axis.
- **New: last-used device and prompt glyphs.**
  Prompts can follow the player's hands with no player setup. New public API, all registered by
  `AddEmpyreanInput()`:
  - `IPlayerInputTracking` — `Get(PlayerId player = default)` returns `PlayerInputState(Player,
    LastUsedKind, LastUsedDevice, PadFamily)`; `DeviceKindChanged(PlayerId, DeviceKind)` and
    `PadFamilyChanged(PlayerId, PadFamily)`, both deferred to `AfterServiceUpdate`. Starts
    `Unknown`. Keys, mouse buttons, the wheel, pad buttons and a stick/trigger crossing
    `DeviceTrackingSettings.AxisActivityThreshold` (default 0.25, `Empyrean:DeviceTrackingSettings`)
    count; cursor motion, drift and state reported at connect do not.
  - `IPromptResolver.ResolvePrompt(ActionId)` / `ResolvePrompt(AxisId, AxisDirection)` returning
    `PromptInfo(GlyphId, DisplayLabel, Source)` with `AxisSource`, `DeviceKind`, `PadFamily` and
    `Direction`; `AxisDirection { Negative, Positive }`.
  - `GlyphIds` — the glyph id vocabulary (`For`, `DirectionOf`, `Unknown`): ids are
    `<device>.<control>` in lower snake case (`keyboard.e`, `mouse.left`, `gamepad.button_a`,
    `gamepad.trigger_right`, `gamepad.stick_left`), chords joined by `+`. The full table is in
    `recipes/device-prompts.md`; key your prompt art on these strings.
  - `IBindingDisplayFormatter.Format(IAxisBinding, AxisDirection)` — a default member, so existing
    formatters still compile (it returns `Format(IAxisBinding)`); `BindingDisplayFormatter`
    overrides it ("S", "LS Up", "Wheel Down", "RT").

### Arcodiant.Empyrean.Input.Glfw

- **New: gamepad polling.** `GlfwInputSource` polls every connected joystick slot that
  GLFW maps as a gamepad once a frame, reporting connects (with name, GUID and pad family — a pad
  present at startup on the first poll), disconnects, and button / axis changes as raw events.
  Triggers are rescaled to 0..1. The `IInputService` it registers seeds a pad's state at connect
  without press edges, releases a disconnected pad's held buttons with release edges, and answers
  the new pad queries; the API is in `Arcodiant.Empyrean.Input` — see its changelog and gamepad
  recipe. `AddEmpyreanInputGlfw()` also registers `IGamepadMappings` over
  `glfwUpdateGamepadMappings` (one registered before the call is kept). **To update:** nothing; add
  pad bindings to use a pad.

### Arcodiant.Empyrean.Ui

- **Added: public UI navigation verbs, a default focus per root, and a UI cancel.** `IUiInput` gains `MoveFocus(UiDirection)` (new enum: `Up`, `Down`, `Left`, `Right`,
  `Next`, `Previous`), `bool Activate()`, `bool StepFocused(int steps)`, `bool Cancel()`,
  `bool WasCancelConsumed` and `event Action<string?> CancelRequested`; `Widget` gains
  `bool DefaultFocus`. The keyboard now drives the same verbs, so Tab, the arrows, Enter / Space and
  slider stepping behave as before. Each verb acts in the focused widget's space (window or surface).
  Directions step the existing linear ring. **Esc is now the UI cancel:** it closes the topmost shown
  `Popup` with `DismissOnOutsideClick` in the focused space (firing `OnDismissed`) and is consumed,
  otherwise it raises `CancelRequested`; in a focused `TextField` it still only blurs the field.
  `DefaultFocus` moves focus to that widget when its root activates, unless the pointer was the last
  input, and `PopupLayer.FocusOnOpen` prefers it. See *Navigation verbs* and *Default focus per root*
  in the retained-widgets guide. **What to update:** a game that reads Esc itself for "back" should
  listen to `CancelRequested` (or gate on `!WasCancelConsumed`), or Esc that closes a context menu
  also triggers its back action. A type that implements `IUiInput` itself (a test double) must add
  the six members.
- **Added: the built-in gamepad path for retained UI.** With a pad
  connected, the d-pad and left stick move focus (`MoveFocus`, holding repeats, the stick has
  hysteresis; Left / Right step a focused slider first), A calls `Activate`, B calls `Cancel`, and the
  right stick scrolls the focused widget's `ScrollView` (or the one under the pointer with nothing
  focused). New `UiFocusSource.Gamepad` is reported by `FocusChanged` for pad focus moves, and
  `Widget.GamepadNavigation` (default `true`, settable on a root or popup layer) opts a root out for
  games that run their own pad UI. See *Gamepad navigation is built in* in the retained-widgets
  guide. **What to update:** on by default, so a game that already drove the UI from pad actions
  through `MoveFocus` / `Activate` now gets each pad input twice; set `GamepadNavigation = false` on
  its roots (or delete its pad glue). A `switch` over `UiFocusSource` should handle `Gamepad`.
- **Added: spatial directional focus navigation, opt-in per container.** `ContainerWidget` gains `FocusNavigation` (new enum `UiFocusNavigation`: `Linear`,
  the default, and `Spatial`) and `bool FocusWrap`. In a `Spatial` container's subtree,
  `MoveFocus(Up / Down / Left / Right)` and the arrow keys move to the nearest focusable that way by
  laid-out rects, preferring one aligned with the focused widget. Nothing wraps unless `FocusWrap`
  is set; with nothing that way the move leaves to a spatial ancestor, else to the ring outside the
  container. `Next` / `Previous` keep the ring. See *Spatial navigation* in the retained-widgets
  guide. **What to update:** nothing unless you want it; set
  `FocusNavigation = UiFocusNavigation.Spatial` on an item grid or a two-panel screen.
- **Added: restore the last-focused widget when a root reactivates.**
  `Widget.RestoreFocusOnActivate` (default `false`, settable on a root or popup layer; setting it on
  a widget under a root throws). A root that opted in remembers its focused widget when its scene
  deactivates, and on reactivating after non-pointer input focus returns to it if it is still shown,
  enabled, focusable and under the root, else `DefaultFocus` applies. Nothing is restored after mouse
  input. See *Default focus per root* in the retained-widgets guide. **What to update:** nothing
  unless you want it; a pad game with a slate that opens and docks sets it on the slate's root.
- **Fixed: a `CursorMode` change no longer counts as pointer use for `DefaultFocus`.** A game releasing (or taking) a cursor lock makes the pointer reappear and jump; that presence or position change was read as the player moving the mouse, so `DefaultFocus` and `RestoreFocusOnActivate` were skipped for a pause menu opened from a mouse-locked game by a pad player. The transition frame is now ignored; a real press, wheel or move afterwards still counts.
- **Fixed: a held left stick no longer moves focus when a menu opens or after a d-pad release.** A stick already past the 0.5 threshold when the pad path activates (a root appears under a held stick), or still held when a d-pad press lets go, was read as a fresh push. It now stays latched until it drops below 0.3 and is pushed again; a direction pushed after the menu is open still moves and repeats as before.
- **Added: a default focus look for `Button` and `Slider`, and `FocusColor` on both.**
  A button eases its fill (or skin tint) to `FocusColor`, a slider its track, while it has focus from
  the keyboard, a navigation verb, `DefaultFocus`, `IUiInput.Focus` or the pad and the pointer isn't
  on it, eased like hover. Focus the pointer gave (hover, click) never shows it, and a hover or click
  onto the focused widget hides it. `ButtonSpec` / `SliderSpec` gain `FocusColor`, and a set
  `FocusColor` counts as a style override like the other colours. See the focus bullet in the
  retained-widgets guide. **What to update:** a game that styled focus itself (swapping `RestColor`
  from `IsFocused`) can delete that code and set `FocusColor` instead; a game that wants no focus look
  sets `FocusColor = RestColor`.

## Older releases

- [0.68 to 0.98](changelog/0.68-0.98.md)
- [0.27 to 0.67](changelog/0.27-0.67.md)
- [0.16 to 0.26](changelog/0.16-0.26.md)
