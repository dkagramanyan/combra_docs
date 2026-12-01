# Release notes

combra's changelog, and pointers to the four model repos' own.

## combra

The authoritative copy is `CHANGELOG.md` in the combra repository; the highlights
below track what changes for a *user* of the library.

### 0.40.0

**Changed (breaking).** {py:mod}`combra.graph` is replaced by a crack grown in straight
segments on the phase map of a labelled micrograph; see {doc}`/examples/crack_growth`.
{py:func}`combra.graph.phase_map` gives the phase of every pixel,
{py:func}`combra.graph.grow_crack` grows the crack (optionally with an easy direction per
grain, for example from an orientation map), {py:func}`combra.graph.fit_crack` fits the
energies to a known crack, {py:func}`combra.graph.crack_distance` scores a path and
{py:func}`combra.graph.plot_crack` draws it. The crack graph of contour vertices, its
shortest energy paths, `EnergyWeights` and the graph plots are removed, and so is the
`networkx` dependency.

**Added.** {py:func}`combra.data.load_crack_labels`: the hand label map and the
hand-traced crack of the bundled cracked micrograph, with the Label Studio annotation they
were made from (importable into Label Studio).

**Effect.** On the bundled crack the fitted model is 19.6 px from the real crack; the
same crack shifted sideways by 60–150 px is fitted no closer than 29.0 px.

### 0.39.0

The angles, semi-axes, areas and free paths are fitted one way: maximum likelihood of
the histogram, with the model integrated over each bin (2°, 1 px, 1 px² and 0.001 µm).
The semi-axes come from the angle polygons. See {doc}`/user_guide/metrics`.

**Changed (breaking).** {py:func}`combra.ellipse.semiaxes` fits the minimum-area ellipse
around the vertices of each angle polygon ({py:func}`combra.angles.vertex_angles`: 0.1 µm
median, no Canny) and leaves out the regions that touch the image frame. The `tol`
argument is gone. The `semi_*` metrics and any saved semi-axes are not comparable with
earlier versions: extract them again.
{py:func}`combra.metrics.fit_exponential_tail` is now the maximum likelihood fit to the
rounded values from their mode on, $k = -\ln(1 + 1/m) / h$ with $m$ the mean excess
over the mode in steps of $h$. It was least squares on $\ln p$ weighted by the counts.

**Fixed.** The ellipse solve of `semiaxes` stopped before its first update and returned
1.2 times the second-moment ellipse of a Canny contour, which is not the minimum-area
ellipse. It now iterates to a relative gap of 10⁻⁶.

**Effect.** On the real WC-Co crops the mean semi-axes of the same fields at 256 and
512 px differ by 1–3 % (11–15 % before). Collapsed generated images no longer add
frame-sized ellipses.

**Known issue.** {py:func}`combra.ellipse.fit_mvee` and
{py:meth}`~combra.data.MicrostructureDataset.generate_beams` still use the old solve.

**Changed (breaking).** {py:func}`combra.metrics.fit_area_distribution` integrates the
lognormal over each bin (it took the density at whole-pixel areas, up to 0.7 % away) and
{py:func}`combra.metrics.fit_free_path_distribution` fits the histogram of the lengths
(within 0.01 % of the unbinned fit). The `area_*` and `mfp_*` fit metrics are not
comparable with earlier versions.

**Changed (breaking).** The angle distribution is fitted by maximum likelihood of its 2°
histogram (`fitting.fit_angle_distribution`) instead of least squares; see
{doc}`/user_guide/angle_fit`. The mode weights sum to 1 and one fit serves every stored
histogram step. The angle metrics and the fits stored in angle parquets are not comparable
with earlier versions: refit both sides. The parametric errors are `nan` when the fit
has no convex and reflex pair of peaks or a sample has fewer than 100 angles.

### 0.38.0

The two area fits of a comparison start at the same area. See {doc}`/user_guide/metrics`.

**Changed (breaking).** {py:func}`combra.metrics.area_metrics` fits the generated sample
from the start $S_0$ of the reference, not from its own mode bin. `area_w2`,
`area_median` and `area_sigma` are not comparable with earlier versions where the two
modes differ. {py:func}`combra.contours.plot_area_grid` and
{py:meth}`~combra.data.MicrostructureDataset.generate_areas` still fit each sample from
its own mode.

**Added.** {py:func}`combra.metrics.fit_area_distribution` takes the start of the fit as
`start`.

**Effect.** On the SAN 256 px small grains the mode jumped between 1 and 4 px as N grew
from 100 to 10 000, and |`area_median`| between 2 and 16 %; it is now 2.0–2.9 % at every N.

### 0.37.0

The mean-free-path metrics also compare the mean of the chord-length distribution. See
{doc}`/user_guide/metrics`.

**Added.** {py:func}`combra.metrics.free_path_metrics` returns `mfp_mean`, the relative
error of the mean $\langle \ell \rangle$ of the Weibull fit past 0.5 µm (`nan` when
either fit fails), and {py:func}`combra.metrics.plot_convergence_table` labels it
δ⟨ℓ⟩. It is not `mfp_lambda`, the error of $\lambda_{\mathrm{Co}} = \pi \sum S / \sum P$.

**Changed.** `combra.metrics.FREE_PATH_KEYS` has five keys, with `mfp_mean` before
`mfp_lambda`, and {py:func}`combra.metrics.compute_all_metrics` returns all five: a model
repo that logs every key gets one more series after the bump. The values of the other
four are unchanged.

**Evidence.** On the WC-Co training crops at 256 and 512 px the mean of the fit equals
the sample mean of the lengths past 0.5 µm to 0.02 %. Against those crops the class mean
of |`mfp_mean`| at N = 10³ is 1.2 / 0.8 % for SAN and 5.9 / 4.4 % for DiffiT at
256 / 512 px.

### 0.36.0

The angle polygons are what the simplification gives: no side is rebuilt. See
{doc}`/user_guide/angles`.

**Changed (breaking).** Angle densities of 0.36 and 0.35 are not comparable: regenerate
the angle parquets and the reference densities.

- {py:func}`combra.angles.vertex_angles` no longer rebuilds short sides: the
  `min_segment_len` of {py:func}`combra.angles.angle_settings` is 0 (was 0.4 µm). The
  rebuilt corners could stick out past the region as thin points, and their angles put
  a kink near 50° on the first mode. A positive `min_segment_len` still rebuilds.
- The removal of vertices within 12° of 180° is gone: Douglas–Peucker leaves almost no
  such vertex (0.04–0.36 % of the angles of the training crops).
- The polygon steps are now: sub-pixel boundary at the Otsu level, Douglas–Peucker at
  0.15 µm, spikes narrower than 0.2 µm removed, three or more vertices kept.

**Effect.** On the 360 WC-Co training crops per class at 512 px (small / medium / large
grains) the first mode of the bimodal fit moves from 90 / 89 / 83° to 100 / 99 / 93°,
the second stays at 239 / 224 / 227°, and the residual of the fit over all bins goes
from 0.077 / 0.080 / 0.085 to 0.074 / 0.067 / 0.080.

**Costs.** A sharp corner the median has rounded reads as two blunt corners: on 200
synthetic canvases the Wasserstein-1 distance to the true angles goes from 29.5° back to
33.9°. The same fields at 256 and 512 px differ by 1.9–3.5° (1.3–1.7° in 0.35). The
empty valley around 180° and the abrupt start of the second mode stay.

### 0.35.0

The angle polygons follow the outline of the cobalt regions, and every region is
measured. See {doc}`/user_guide/angles`.

**Changed (breaking).** Angle densities of 0.35 and of earlier versions are not
comparable: regenerate the angle parquets and the reference densities.

- {py:func}`combra.angles.vertex_angles` traces the boundary of a region between the
  pixels, where the filtered image crosses its Otsu level. The chain of boundary pixels
  it used before put the angles of small regions on the pixel grid.
- The Douglas–Peucker tolerance is 0.15 µm (was 0.4 µm), so the sides stay on the
  outline; vertices within 12° of 180° are then removed as boundary noise.
- A side under 0.4 µm is rebuilt into the corner its two neighbours point to. Before, a
  side under 0.7 µm was removed with one of its vertices, and the chord that closed the
  polygon could cut across the region or the carbide.
- Spikes narrower than 0.2 µm are removed (was 0.4 µm).
- Triangles are kept. They were dropped since January 2026 by a test left from an
  earlier contour format.
- A region at the frame is kept, without its vertices on the frame; before, it was
  dropped. `border_eps` is removed.
- {py:func}`combra.angles.preprocess_image` returns the median-filtered grey image, not
  its Otsu binary, and `vertex_angles` returns `float64` polygons.
- {py:func}`combra.angles.angle_settings`: `tol` is 0.15 µm and `min_segment_len`
  0.4 µm, now the side under which a side is rebuilt.

**Effect.** On the 360 WC-Co training crops per class at 512 px (small / medium / large
grains) the polygons go from 33k / 14k / 9k to 127k / 47k / 27k and the angles from
194k / 85k / 62k to 754k / 280k / 166k; 0.2–1.1 % of the cobalt area is left without a
polygon. The first mode of the bimodal fit moves from 77 / 82 / 80° to 90 / 89 / 83°
and the second from 256 / 242 / 245° to 241 / 223 / 228°. On 200 synthetic canvases
with exact angles the Wasserstein-1 distance to the truth goes from 33.6° to 29.5°; on
the canvas of `synth.benchmark(seeds=[0])` the IoU with the true regions goes from 0.64
to 0.81, the RMS edge error from 0.97 to 0.55 px, the corner recovery from 0.25 to 0.53
and the reflex share from 0.28 to 0.35 (truth 0.50).

**Costs.** The density has a shoulder at 140–165° and no angle between 168° and 192°,
which two Gaussians do not describe: the first-peak residual of the fit is
0.10 / 0.09 / 0.09 (was 0.10 / 0.07 / 0.06), and the fitted widths and amplitudes are
less stable than the positions. The same fields at 256 and 512 px differ by 1.3–1.7°
(Wasserstein-1; 0.2–0.4° before).

### 0.34.0

The binder mean free path joins the cobalt areas: per image, between two samples, and
per dataset. See {doc}`/user_guide/areas`.

**Added.**

- {py:func}`combra.contours.free_paths`: the area $S$ and the Crofton boundary length
  $P$ of every cobalt region off the image frame and of at least 0.16 µm², their mean
  chord lengths $\ell = \pi S / P$, and the image's mean free path
  $\lambda_{\mathrm{Co}} = \pi \sum S / \sum P$.
- {py:func}`combra.metrics.fit_free_path_distribution`: a two-parameter Weibull fitted
  by maximum likelihood to the chord lengths past 0.5 µm.
- {py:func}`combra.metrics.free_path_metrics`: `mfp_w2`, the 2-Wasserstein distance
  between two fits; `mfp_scale` and `mfp_shape`, the relative errors of the Weibull
  scale and shape; `mfp_lambda`, the relative error of the mean $\lambda_{\mathrm{Co}}$.
- {py:meth}`combra.data.MicrostructureDataset.generate_free_paths` writes
  `free_paths_n{N}.parquet` (`combra.io.FREE_PATHS_SCHEMA`), as `generate_areas` does
  for the areas.

**Changed.** {py:func}`combra.metrics.compute_all_metrics` also returns the four
`mfp_*` keys, from the same cobalt mask as the areas: a model repo that logs every key
gets four more series after the bump.

**Evidence.** On the WC-Co training crops and 10 000 generated images per class (real,
SAN and DiffiT at 256 px, real and SAN at 512 px), the mean $\lambda_{\mathrm{Co}}$
equals that of the wc_cv analysis to four decimals. The Weibull fit keeps 79–91 % of the regions and is as close to them
(KS 0.006–0.019) as a Weibull times a smooth step fitted to all lengths, with half the
parameters.

### 0.33.0

The angle polygons follow the cobalt regions: the angle distributions start and end at
zero density, and the same fields at 256, 512 and 1024 px agree within 0.7°.

**Changed (breaking).**

- {py:func}`combra.angles.vertex_angles` traces the boundary of every cobalt region of
  the Otsu binary. It traced the outer borders of the Canny edges of the 0/127/254 map,
  which joined pools 1–3 px apart into one polygon, with chords across the carbide and
  angles near 0° and 360° at the joins.
- Spikes narrower than the tolerance (0.4 µm) are removed: a cobalt film thinner than
  the tolerance cannot be drawn as a polygon, and its tip read as an angle near 0°.
- The shortest polygon side is 0.7 µm (was 0.8 µm).
- {py:func}`combra.angles.preprocess_image` returns the 0/255 binary, which
  `vertex_angles` reads; it raises on the old map. The crack graph and the MVEE fit
  still read the three-level map (`combra.angles._core.binary_map`), unchanged.

**Effect.** On the real crops, the share of angles under 20° falls from about 5 % to
1.5 % and over 340° from about 2 % to none, for SAN and DiffiT alike; the Wasserstein-1
distance between the 256 and 1024 px angles of the same fields falls from 3.7–7.4° to
0.4–0.7°. On synthetic images with exact angles, medium grains come 3.8 / 4.3 / 1.3°
closer to the truth at 256 / 512 / 1024 px and large grains 3.2 / 3.0 / 0.5°; small
grains 1.5° closer at 256 px but 0.6° and 5.7° further at 512 and 1024 px, where the old
false angles near 0° and 360° filled in part of the reflex mode every method
underestimates.
About 30 % fewer angles per image. The semi-axes and the cobalt mask are unchanged.

### 0.32.0

**Added.**

- {py:meth}`combra.data.MicrostructureDataset.generate_areas` writes the cobalt
  regions of every image to `areas_n{N}.parquet`, one row per class, as
  `generate_angles` and `generate_beams` do: the area of every region of the 0.4 µm
  cobalt mask, whether it touches the frame, the per-image cobalt fractions, and per
  step the area density and its lognormal fit in µm². See {doc}`/user_guide/areas`.
- `combra.io.AREAS_SCHEMA`, the layout of that parquet.

**Performance.** `generate_areas` reads the HDF5 file in blocks aligned to its chunks
and builds no image cache: 10 000 generated 512 px images per class of three classes
take about 50 s with 16 workers, against about 15 min reading one image at a time,
which decompresses a whole 256-image chunk for every image.

### 0.31.0

One angle pipeline, with every setting a length on the sample. The second angle
version (P6, `v2`) is removed, and with it the `v1` / `v2` names.

**Changed (breaking).**

- The angles take their settings from the pixel size,
  {py:func}`combra.angles.angle_settings`: a 0.1 µm median (was the 0.4 µm of the
  cobalt mask), a Douglas–Peucker tolerance of 0.4 µm (was 3 px) and a shortest
  polygon side of 0.8 µm (was 5 px); an image coarser than 0.15 µm per pixel is
  enlarged twice first. See {ref}`pixel-size`.
- Why: the 0.4 µm median rounded the corners off before the polygons were made, so at
  1024 px the convex mode piled up near 125°, and a tolerance fixed in pixels meant
  0.6 µm at 256 px but 0.15 µm at 1024 px. On synthetic images with exact angles the
  Wasserstein-1 distance to the truth goes from 28 / 39 / 48° to 29 / 27 / 22° at 256 /
  512 / 1024 px; on the real crops the distance between the 256 and 1024 px angle
  distributions of the same fields from 37.5° to 5.5°.
- {py:func}`combra.angles.vertex_angles`, {py:func}`combra.angles.extract_polygons`,
  {py:func}`combra.contours.areas` and {py:func}`combra.ellipse.semiaxes` are functions:
  `vertex_angles(prep, pixel_size=px)`, `extract_polygons(image, pixel_size=px)`,
  `areas(image, pixel_size=px)`, `semiaxes(image, pixel_size=px)` (it took the map; now
  the image, same numbers).
- The cobalt fraction, the cobalt regions and the semi-axes keep the 0.4 µm median:
  {py:func}`combra.contours.cobalt_mask` (new) and {py:func}`combra.contours.median_radius`
  (moved from `combra.angles`).
- Removed: `vertex_angles.v2`, `extract_polygons.v2`, `contours.areas.v2`,
  `ellipse.semiaxes.v2`, `angles.pool_mask`, `angles.pool_regions`,
  `angles.settings_for_scale`; the `method` argument of the metrics. The training
  metrics ({py:func}`combra.metrics.self_test`,
  {py:func}`combra.metrics.distributed.distributed_metrics`) return one set of angle keys
  without the `v1_` / `v2_` prefix and without `pi`.
- {py:meth}`combra.data.MicrostructureDataset.generate_angles` takes `angles_tol` and
  `min_segment_len` from the pixel size by default and records the settings in the
  parquet.
- {py:mod}`combra.synth` measures real and rendered images with the angle pipeline
  and the cobalt mask at `synth.PIXEL_SIZE` (0.149 µm per pixel).

### 0.30.0

The v1 median filter is sized on the sample, not in pixels, so v1 needs the pixel
size. Also the areas of the cobalt regions and the cobalt fraction (0.29.0 was never
released). **Changed values:** every v1 angle, semi-axis and area result, through
the new median radius.

**Changed (breaking)**

- {py:func}`~combra.angles.preprocess_image`, `contours.areas.v1` and
  `angles.extract_polygons.v1` take `pixel_size`, the length of one pixel on the
  sample in µm, and raise `ValueError` without it (or an explicit `disk`). The
  median radius is `combra.angles.median_radius` of it: 0.4 µm, so 2, 4 and
  8 px for the 256, 512 and 1024 px WC-Co crops, where it was 3 px at every size.
  `disk=3` reproduces earlier results. See {ref}`pixel-size`.
- The metric functions pass it on: `pixel_size` of
  {py:func}`~combra.metrics.compute_all_metrics`, `compare_samplers`, `self_test`
  (with `images`) and the distributed `precompute_reference` / `gather_generated`.
  {py:class}`~combra.data.MicrostructureDataset`, `sweep_angles`, `compare_folders`
  and `all_metrics_by_sample_size` read the h5 root attribute `pixel_size_um` when
  `pixel_size` is not given. v2 does not use it.
- Prep caches carry the median radius in their name and are rebuilt once.

**Why.** At a fixed 3 px the filter covered 0.6 µm at 256 px but 0.15 µm at 1024 px:
it erased thin cobalt films in the small images and kept the dark rim of the pools in
the large ones. The cobalt fraction of the WC-Co training crops then missed the
alloys' cobalt volume fraction by −15 to +14 %; at 0.4 µm it is within 2.4 % at all
three sizes.

**Added**

- `combra.angles.median_radius`, `combra.angles.MEDIAN_RADIUS_UM` and
  `combra.data.SEM_PIXEL_SIZE` (0.049687 µm, the native pixel of the WC-Co
  micrographs and of the bundled sample).

- {py:mod}`combra.contours` areas: `contours.areas.v1` / `.v2` return the area of
  every cobalt region of an image and its cobalt fraction.
- {py:func}`~combra.metrics.fit_area_distribution` (a lognormal distribution past the
  mode) and {py:func}`~combra.metrics.area_metrics`;
  {py:func}`~combra.metrics.compute_all_metrics` gains the keys `area_w2`,
  `area_median`, `area_sigma` and `co_fraction` (`area_kw` selects the version).
- {py:func}`~combra.contours.plot_area_grid`: the area densities with their lognormal
  fits, the counterpart of {py:func}`~combra.ellipse.plot_semiaxis_grid`.
- {py:func}`~combra.metrics.plot_convergence_table` labels the new rows
  $W_2(S)$, $\delta S_m$, $\delta\sigma$ and $\delta\varphi$.

**Fixed**

- Examples called `Ultra_Co11` the small-grain class and `Ultra_Co25` the
  medium-grain one; `Ultra_Co25` has the finest grains, `Ultra_Co11` medium and
  `Ultra_Co6_2` the coarsest.

### 0.28.0

The angle Wasserstein distances compare the bimodal fits, not the histograms, as the
semi-axis $W_2$ compares the fitted exponential tails. **Changed values:** every angle
`w1`, `w2`, `circular_w1` and `circular_w2`; on the WC-Co sets $W_2$ is 15 – 30 %
smaller than before.

**Changed**

- {py:func}`~combra.metrics.compute_all_metrics`,
  {py:func}`~combra.metrics.compute_wasserstein_metrics` and the parquet comparisons
  compute the distances between the two fitted curves. A fit that fails outright
  gives `nan`; a fit only screened as degenerate still has a distance. See
  {doc}`user_guide/angle_fit`.
- {py:func}`~combra.metrics.self_test` with `images` fails when an angle version
  finds no vertex, instead of requiring finite distances.

**Added**

- {py:func}`~combra.metrics.plot_consistency_table`: the Kendall $\tau_b$ table of
  {py:func}`~combra.metrics.training_metric_consistency` in the layout of
  {py:func}`~combra.metrics.plot_convergence_table`, which gains `metric_groups`
  (bracketed, named row groups) and is sized by its font for a two-column page.
- {py:func}`~combra.ellipse.plot_semiaxis_grid`: semi-axis densities with their
  fitted exponential tails, the counterpart of `angles.plot_density_grid`.

### 0.27.0

The semi-axis tail is written $p(x) = a \, e^{k (x - x_0)}$. **Breaking:** the keys
`semi_major_amp` / `semi_minor_amp` are now `semi_major_a` / `semi_minor_a`, and
`TailFit.amp` is `TailFit.a`.

**Changed**

- {py:func}`~combra.metrics.fit_exponential_tail` returns $a = p(x_0)$, the fitted
  density at the start of the tail, where 0.26.0 returned the line extrapolated to
  $x = 0$. Its relative error is the new `semi_major_a` / `semi_minor_a` key of
  {py:func}`~combra.metrics.semiaxis_metrics` and
  {py:func}`~combra.metrics.compute_all_metrics`; $k$, $x_0$ and `w2` are unchanged.
  See {doc}`user_guide/metrics`.
- {py:func}`~combra.metrics.plot_convergence_table` labels the big and small
  semi-axis $A$ and $B$ ($W_2(A)$, $\delta k_A$, $\delta a_A$, ...).

### 0.26.0

MVEE semi-axis metrics in {py:func}`~combra.metrics.compute_all_metrics`, and the
N-sweep convergence table. Angle and image-feature values are unchanged.

**Added**

- **`combra.ellipse.semiaxes`**, two versions like the vertex angles:
  `combra.ellipse.semiaxes.v1` gives the big and small MVEE semi-axis of
  every grain in the {py:func}`~combra.angles.preprocess_image` map,
  `combra.ellipse.semiaxes.v2` the same on the v2 detection mask. See
  {doc}`user_guide/beams`.
- **Exponential-tail semi-axis metrics.** {py:func}`~combra.metrics.fit_exponential_tail`
  fits $p(x) = p_0 e^{kx}$ to a semi-axis distribution from its mode on, by least
  squares on $\log p$ weighted by the bin counts (unweighted, the slope drifted with
  the sample size). {py:func}`~combra.metrics.semiaxis_metrics` compares two samples
  per semi-axis: the 2-Wasserstein distance between the fitted tails and the relative
  errors of $k$ and $p_0$.
- {py:func}`~combra.metrics.compute_all_metrics` returns `semi_major_w2`,
  `semi_major_k`, `semi_major_amp`, `semi_minor_w2`, `semi_minor_k` and
  `semi_minor_amp`, from v1 semi-axes unless `semiaxis_kw={'method': 'v2'}`. The
  distributed training metrics do not compute them.
- **{py:func}`~combra.metrics.convergence_table`** and
  **{py:func}`~combra.metrics.plot_convergence_table`**: an N-sweep as one row per
  kind, resolution and metric — the $m_\infty + b N^{-1/2}$ fit at two sample sizes,
  the change between them, and a Kendall $\tau_N$ trend test — drawn as a shaded
  table. See {doc}`user_guide/metrics`.

### 0.25.1

- New {py:func}`combra.metrics.require_backbones`: checks that the FID, CMMD and
  FD-DINOv2 backbone weights are in the local caches, without loading them or using
  the network, and raises listing every missing file. The model repositories call it
  first at training start; their `download_models.sh` is where the weights come from.
- The image-feature metrics no longer touch the network when the weights are cached.
  DINOv2 was loaded without a branch name, so torch.hub first asked github.com for the
  default branch, with no timeout; on an offline cluster node that stalled a training
  start for over 10 minutes. With `HF_HUB_OFFLINE=1` a missing DINOv2 or Inception file
  now raises at once instead of starting a download that hangs.

### 0.25.0

The two angle methods are now two versions of one function, and the training-time
metrics report both. **Breaking:** `combra.angles.vertex_angles` is a namespace,
`combra.experimental` is gone, and v1 angle values change where `min_segment_len`
was left at its default.

**Changed**

- **`combra.angles.vertex_angles.v1`** is P0 (the method of 0.21 – 0.24),
  **`combra.angles.vertex_angles.v2`** is P6 (was
  `combra.experimental.vertex_angles`). Calling `vertex_angles(...)` itself raises
  `TypeError`. `extract_polygons` and `output_directory` follow the same `.v1` /
  `.v2` pattern; `combra.angles.settings_for_scale`, `pool_mask`,
  `pool_regions` and `Region` are now in {py:mod}`combra.angles`. See
  {doc}`user_guide/angles` and the `angles_v2` page (removed in 0.31.0).
- **`min_segment_len` defaults to 5** (was 10) in v1,
  {py:meth}`~combra.data.MicrostructureDataset.generate_angles` and the image-batch
  metrics. At 10 most small pools were pruned to triangles (83 / 70 / 41 % of the
  real pools at 256 / 512 / 1024 px), a spurious peak near 45° with no reflex
  vertex, and at 256 px every training tick reported `nan` for the six
  bimodal-Gaussian metrics. The trade-off is in {doc}`user_guide/angles`.
- **The metrics take the version**: `images_to_pooled_angles` /
  `images_to_angle_density` have `method='v1' | 'v2'` and pass the version's own
  keyword arguments through, so `border_eps`, `tol` and `min_segment_len` are no
  longer named parameters; {py:func}`~combra.metrics.compute_all_metrics` reaches
  it through `angle_kw={'method': 'v2'}`.
- **The bimodal fit follows the angle version.** v1 densities keep the
  amplitude fit (keys `amp1`, `amp2`); v2 densities are fitted with one mass share,
  `combra.fitting.fit_bimodal_share` (key `pi`), as P6 was up to 0.21.
- **Training-time metrics in two angle sections.** The sharded harness
  ({py:mod}`combra.metrics.distributed`) extracts both versions and returns
  `v1_<key>` (ten keys) and `v2_<key>` (nine, `pi` in place of the amplitudes),
  and `fid` / `cmmd` / `fd_dinov2` once. The model repos (v0.8.0) log them under `Metrics_v1/combra_*`,
  `Metrics_v2/combra_*` and `Metrics/combra_*` ({doc}`models/spec`, §6 – §7).
- {py:func}`~combra.metrics.self_test` runs both versions and, with `images=`,
  no longer requires the bimodal-Gaussian keys: four real images can fit
  degenerately while the full reference does not, which aborted 256 px training
  runs at random.
- {py:func}`~combra.metrics.compute_all_metrics` returns `nan` angle keys when a
  side has no vertex angle, instead of raising, and still computes the image
  metrics.

**Fixed**

- The sharded training metrics gather the angles as float64: a float32 cast moved
  lattice angles across a bin edge at steps such as 2 or 10, so the angle keys
  differed from {py:func}`~combra.metrics.compute_all_metrics` (step 5 was not
  affected).
- The angle extraction pool of {py:mod}`combra.metrics.distributed` is sized by the
  ranks on one machine (`LOCAL_WORLD_SIZE`), not by the global world size.

**Moved**

- The mass-share fit: `combra.experimental.fit_bimodal_gaussian` ->
  `combra.fitting.fit_bimodal_share` (result `BimodalShareFit`),
  `combra.experimental.truncated_bimodal_gaussian` ->
  `combra.stats.truncated_bimodal_gaussian`.

**Documentation**

- The model spec and the four model pages describe the three metric sections and
  the `combra <v>` field of the `[startup]` line; `pi` is gone from the key lists.
- The experimental page became the `angles_v2` page (removed in 0.31.0); the v1 page cites the
  pipeline's paper and discusses the choice of `min_segment_len`.
- The model pages name the WC-Co training zips `imagenet_9to4_1024x1024_<r>x<r>.zip`
  again (the model repos' v0.7.1): the 1080-original-crop sets took over those
  names and the old 8640-image zips are gone.
- All four model pages and the model spec make `bash download_models.sh` (with the
  `MODEL_CACHE` override) the weight-prefetch step, as san-v2 already did (the model
  repos' v0.7.2): edm2 and StyleSwin gained the script, StyleSwin dropped
  `styleswin-download-models`, and edm2 / DiffiT keep `<model>-download-models` only
  as the VAE fallback. The scripts now put the CMMD CLIP weights in the HuggingFace
  hub cache, where open_clip reads them, and edm2 no longer overrides `HF_HOME` when
  it loads the VAE, which had hidden that cache from an offline CMMD.

### 0.24.0

**Added**

- {py:func}`combra.metrics.training_metric_consistency`: Kendall $\tau_b$ between
  each angle statistic (`w2`, `mu1`, `mu2`, `sigma1`, `sigma2`, `amp1`, `amp2`) and
  each image metric (FD-DINOv2, CMMD, FID) over all evaluations of one training run,
  read with {py:func}`combra.io.read_tb_scalars`, with a moving-block bootstrap 95 %
  interval. One row per pair: the data of the consistency heatmap.

### 0.23.0

**Changed**

- **The angle pipeline is again the one that wrote the training-time TensorBoard
  metrics of June – July 2026** (`wc_cv/tensorboards`, combra commit `ec3674f`).
  On the five bundled images the angles, the densities, the fit and all ten
  angle metrics are bit-identical to that code. Angle values, fitted parameters
  and all angle metrics change against 0.22.0.
- {py:func}`combra.fitting.fit_bimodal_gaussian` fits the untruncated sum of two
  normals `amp1 N(mu1, sigma1) + amp2 N(mu2, sigma2)` from the fixed start
  `(100, 240, 30, 30, 1, 1)`, means free, by Levenberg–Marquardt with lmfit's
  bound transform: the lmfit fit of June 2026, without the lmfit dependency, and
  bit-identical to it on 1113 stored densities. The phantom-mode screening is
  kept. See {doc}`user_guide/angle_fit`, §3–§4.
- {py:func}`combra.angles.preprocess_image` uses the exact disk median again (in
  place of a 5×5 `cv2.medianBlur`), with the June border rank; `exact_median` is
  gone. The beam fit and the crack graph keep the 0.22 median through the new
  `fast_median=True`, so their results do not change.
- {py:func}`combra.metrics.wasserstein_density_metrics` interpolates both
  densities onto one 1024-point grid again. POT's `ot.wasserstein_circle` can
  return about 360° minus the true circular distance on such grids; none of 528
  pairs of stored real densities is affected.
- `combra.stats.truncated_bimodal_gaussian` is removed; the truncated share
  model stays in `combra.experimental`.

### 0.22.0

**Changed**

- **The angle fit has six parameters again (breaking; the metric key `pi` is
  gone and stored fits must be refitted).**
  `combra.fitting.fit_bimodal_gaussian` fits the two means, widths and
  amplitudes, as before 0.13.0, and returns
  `BimodalGaussianFit(curve, mus, sigmas, amps)`;
  `combra.stats.truncated_bimodal_gaussian` takes `amp1`, `amp2`. See
  {doc}`user_guide/angles` and {doc}`user_guide/angle_fit`.
- The bimodal-Gaussian metrics are keyed `mu1`, `mu2`, `sigma1`, `sigma2`,
  `amp1`, `amp2`: {py:func}`~combra.metrics.compute_all_metrics`,
  {py:func}`combra.metrics.distributed.distributed_metrics` and the parquet
  comparisons return ten angle keys rather than nine, the comparison records
  carry `amp_m` in place of `pi_m`, and
  {py:func}`~combra.metrics.plot_metrics_overlay` draws `A₁` and `A₂`. A
  training loop that logged `combra_pi` logs `combra_amp1` and `combra_amp2`.
- The parquet column `angles_gauss_shares` is `angles_gauss_amps`. Parquets
  written by 0.13.0 - 0.21.0 no longer compare; regenerate them, or refit them
  from their stored densities.
- `AngleSummary` has `amps` in place of `pi`; `MIN_OCCUPIED_BINS` is 6.

**Added**

- `combra.experimental` holds the mass-share model that was the fit of
  0.13.0 - 0.21.0: `combra.experimental.fit_bimodal_gaussian` (five
  parameters, the total fixed to the histogram's mass),
  `truncated_bimodal_gaussian(..., weight, total)` and the result
  `BimodalGaussianFit(curve, mus, sigmas, shares, total)`. On 30 real angle
  densities it returns the values of 0.21.0 bit for bit, and the six-parameter
  fit those of 0.12.0. See the `angles_v2` page (removed in 0.31.0).

### 0.21.0

**Changed**

- **The angle method of {py:mod}`combra.angles` is P0 again (breaking; angle
  results of 0.15.0 - 0.20.2 are P6 and not comparable with new ones).**
  `combra.angles.vertex_angles` reads the map of
  {py:func}`~combra.angles.preprocess_image`, simplifies each contour with
  Douglas–Peucker at `tol=3`, prunes the segments shorter than
  `min_segment_len=10` and measures the angle between the chords at every
  vertex. These are the functions that were in `combra.legacy`, unchanged;
  `extract_polygons` and `output_directory` (folders named `_msl{msl}`) moved
  with them. See {doc}`user_guide/angles`.
- **P6 is `combra.experimental`.**
  `combra.experimental.vertex_angles`,
  `combra.experimental.settings_for_scale`, `pool_mask`,
  `pool_regions`, `extract_polygons`, `output_directory` and `Region` moved
  there from `combra.angles`, unchanged, with the `scale` argument and the
  `_tol` / `_scale` folder names. On the bundled images both methods return
  the arrays of 0.20.2 bit for bit under their new names. See
  the `angles_v2` page (removed in 0.31.0).
- {py:meth}`~combra.data.MicrostructureDataset.generate_angles`,
  {py:func}`~combra.data.sweep_angles` and the image-batch angle metrics
  (`images_to_pooled_angles`, `images_to_angle_density`, and through them
  {py:func}`~combra.metrics.compute_all_metrics` and
  {py:func}`~combra.metrics.distributed.distributed_metrics`) extract with P0: `tol` /
  `angles_tol` defaults to 3, `min_segment_len` (default 10) is back and `scale`
  is gone. `run_meta.extraction_params` is `(method, angles_tol,
  min_segment_len, keep_contours)` with `method = 'p0'`; old parquets still
  load. The angles image cache holds the P0 map again (cache version 5, rebuilt
  once).
- `resolve_overlay_rows`, {py:func}`~combra.angles.plot_overlay_grid` and
  `combra.metrics.find_kimg_parquets` take `msl` in place of `tol` / `scale`
  and read the `_msl` folders; a manifest entry no longer carries a `scale`.

**Removed**

- **P7**, the facet method that was `combra.experimental`, with its
  `gradient_snap` and `facets`.
- **`combra.legacy`**: its functions are {py:mod}`combra.angles`' now.

**Documentation**

- {doc}`user_guide/angles` describes P0 and the `angles_v2` page (removed in 0.31.0)
  describes P6; the P0 and P7 pages are gone. The worked examples follow:
  {doc}`examples/angles` starts from one image, the `angles_v2` page (removed in 0.31.0)
  runs P6 and compares it with P0.

### 0.20.2

**Fixed**

- `compute_all_metrics(angle_kw={'workers': N})` and
  `all_metrics_by_sample_size(..., angle_kw=...)` no longer raise a duplicate
  `workers` `TypeError`.
- `resolve_overlay_rows` / `plot_overlay_grid` take `tol=None` for manifests
  whose sources all carry a `scale`.

### 0.20.1

**Fixed**

- `scale` also reaches the image-batch angle metrics
  (`combra.metrics.images_to_pooled_angles`, `images_to_angle_density`, and so
  `compare_folders(..., angle_kw={'scale': s})`), so the image-level comparisons
  can use the same physical settings as the parquet extraction.

### 0.20.0

**Added**

- `scale` in `combra.angles.vertex_angles` (and `pool_regions`,
  `MicrostructureDataset.generate_angles`, `sweep_angles` through its keyword
  arguments): the image pixels per native micrograph pixel. The Douglas–Peucker
  tolerance, the median filter and the smallest pool kept then follow
  `combra.angles.settings_for_scale`, which reproduces the settings the
  P6 benchmark validated at 256, 512 and 1536 px of the 1536 px field, so angle
  densities of different resolutions are measured with the same physical
  settings. Without `scale` nothing changes. See
  the `angles_v2` page (removed in 0.31.0).
- `combra.angles.output_directory` names folders of scaled extractions
  `..._scale{scale:.4g}`; `resolve_overlay_rows` / `plot_overlay_grid` accept a
  fifth manifest element `scale` per source, and
  `combra.metrics.find_kimg_parquets` a `scale`. The parquet's
  `run_meta.extraction_params` records `scale`, `median` and `min_area`.

### 0.19.1

**Fixed**

- {py:func}`combra.metrics.distributed.distributed_metrics` returns the nine
  angle keys as `nan` (and still the image metrics) when the *reference* angle
  density is empty, as it already did for an empty generated side. A reference
  too small to resolve grain contours (san-v2's 16 px stage) used to discard
  `fid` / `cmmd` / `fd_dinov2` at every evaluation.
- `combra.metrics.distributed.angle_workers` divides the CPUs the process may
  use (its affinity, i.e. a SLURM allocation) instead of every core of the node.

### 0.19.0

**Added**

- {py:func}`combra.metrics.distributed.precompute_reference` takes
  `dihedral=True`, which expands each rank's shard to its 8 dihedral transforms
  (`combra.metrics.dihedral_expand`: rotations by multiples of 90 degrees, with
  and without a horizontal flip) before extraction. Use it when a model trains on
  the original images with a random dihedral augmentation: the reference is then
  the augmented distribution the generator learns.

**Documentation**

- The model pages and {doc}`models/spec` follow the four model repos' v0.7.0.
  The training zips are now `imagenet_9to4_orig_<r>x<r>.zip`: the 1080 unique
  WC-Co crops (360 per class, stamped `class_names`
  `['Ultra_Co25', 'Ultra_Co11', 'Ultra_Co6_2']`) instead of the 8640 images that
  stored each crop in all 8 dihedral orientations, so an epoch is 1080 images.
  All four repos take a training-only `--augment True/False` (default `True`): a
  uniformly random dihedral transform (rot90 × horizontal flip) per training
  item. Eval, grid and reference loaders never augment; instead the combra
  reference is built with `dihedral=<augment>`, so it is the 8 × 1080 transforms
  the generator trains on (`--combra-ref-count N` caps originals, giving 8N).
  Against the stored 8640 images this reference scores FID 0.006 and
  FD-DINOv2 0.05, where the unexpanded originals would add about 4 FID and 13
  FD-DINOv2 of orientation bias. All four pin combra v0.19.0.

### 0.18.0

**Documentation**

- The model pages and {doc}`models/spec` follow the four model repos' v0.6.0.
  Horizontal flip is gone everywhere: no repo has a `--mirror` option any more.
  `--snapshot-keep-last N` (default now 1 in all four) keeps the N newest
  snapshots plus the best by each of `combra_fid`, `combra_fd_dinov2` and
  `combra_cmmd`, and each snapshot tick logs a `Best snapshots:` line; the next
  progressive stage starts from the best-FID snapshot. The recipes are updated:
  san-v2 trains progressively from a 16² stem with `--syn-layers 6`; EDM2-v2
  counts the LR rampup in iterations and its img1024 presets take the img512
  values; DiffiT-v2 trains at batch 256 at 256², evaluates in the training
  precision and generates with DDPM 250; StyleSwin-v2's presets use the upstream
  TTUR learning rates, linear LR decay, bCR at 256 and spectral norm in D. All
  four pin combra v0.18.0.

**Changed**

- FD-DINOv2 now matches the dgm-eval reference implementation (Stein et al.,
  2023), which NVlabs EDM2 also follows: the default backbone of
  {py:func}`combra.metrics.compute_fd_dinov2` (and of
  {py:func}`combra.metrics.compute_all_metrics` and
  {py:func}`combra.metrics.distributed.distributed_metrics`) is `dinov2_vitl14`
  instead of `dinov2_vitb14`, and images are PIL-bicubic resized to 224 x 224
  instead of bilinear-resized as float tensors. **FD-DINOv2 values change: values
  from 0.17.1 and earlier are not comparable** with new ones. The ViT-L/14
  weights (1.2 GB) download from `torch.hub` on first use, so offline machines
  must prefetch `dinov2_vitl14_pretrain.pth`.

**Fixed**

- CMMD now L2-normalizes each CLIP embedding before the kernel, as Google's CMMD
  does, in {py:func}`combra.metrics.compute_all_metrics`,
  {py:func}`combra.metrics.distributed.distributed_metrics` and
  `cmmd_from_features` alike (the last also normalizes already-saved raw
  features). **CMMD values change scale: values from 0.17.1 and earlier are not
  comparable** with new ones.
- The five bimodal-Gaussian keys are `nan` when a density has fewer than 5
  occupied bins, the fit's parameter count, instead of finite but meaningless
  numbers (three generated angles used to give a finite `mu1`, `sigma1` and
  `pi`). Real angle densities have far more bins and are unaffected.
- {py:func}`combra.metrics.distributed.distributed_metrics` returns `nan` for
  `fid` and `fd_dinov2` when either side has fewer than two images, as
  {py:func}`combra.metrics.compute_all_metrics` does, instead of raising.
- An empty rank shard now yields CLIP and DINOv2 features of shape `[0, D]`
  rather than `[0, 0]`, so it gathers cleanly with the other ranks' rows.
- FID features with `dims` below 2048 are average-pooled over the Inception
  block's spatial map, as pytorch-fid does, instead of making `compute_fid`
  raise. The default 2048 is unchanged.

**Documentation**

- The API reference is one page, {doc}`api/index`, listing the 42 high-level
  functions by task (data, measurement, comparison, plotting, crack graph,
  benchmark, training loop, alternative methods, errors). Pipeline stages,
  helpers, result containers and constants no longer have pages; they are still
  importable and unchanged. Nothing in combra changed.
- The site follows the NumPy and SciPy layout: the top-level sections are header
  links, the landing page is four cards, the user guide is grouped into Getting
  started, Fundamentals and Extras, and the API reference is one page per module
  with its functions grouped by task, stability labels, and the conventions.
- The polyamide fracture dataset and its two plotters are back in the
  reference, on the {py:mod}`combra.data` page, with a worked example,
  {doc}`examples/polyamide`.
- The synthetic benchmark, P0 and P7 each have a user-guide page,
  {doc}`user_guide/synth`, `user_guide/legacy` and
  `user_guide/experimental`, and a worked example,
  {doc}`examples/synth`, `examples/legacy` and
  `examples/experimental`.
- The worked examples are a gallery ({doc}`examples/index`): each is a Python
  script the build runs, with its figures shown interactively on the page and
  downloadable as `.py` or `.ipynb`. Reference pages list the examples that use
  a function.
- New pages: {doc}`development/api_policy` (what stable, legacy and experimental
  mean, versioning and the deprecation cycle) and {doc}`getting_started/citing`.
  {doc}`getting_started/installation` documents the extras, and
  {doc}`development/testing` the asv benchmarks.

### 0.17.1

**Fixed**

- {py:meth}`combra.data.PolyamideFractureDataset.generate` no longer hangs. The
  fractal box counting always uses its numba kernel now, so the constructor's
  self-check no longer starts PyTorch before the worker pool forks. The values
  are unchanged.

**Removed**

- The empty `graph` extra; its dependencies have been core since 0.17.0.

### 0.17.0

Fewer dependencies and less code; every angle, fit, parquet, metric value and
figure is unchanged.

**Removed**

- The `scikit-learn`, `matplotlib` and `mpire` dependencies. `networkx` is a core
  dependency again and the `graph` extra is an empty alias.

**Changed**

- `plot_paths` reads the `path_len_pixels` column that
  `find_shortest_energy_paths` writes; drop any rename to
  `path_len_pixel`.
- Importing the metrics plots no longer loads tensorboard, and the fractal
  module no longer loads torch until it is used.

**Fixed**

- {py:meth}`~combra.data.MicrostructureDataset.generate_angles` and
  {py:meth}`~combra.data.MicrostructureDataset.generate_beams` write the
  per-image series in image order, so repeated runs give identical parquets.
- `plot_graph` draws edge types outside 0–3 in gray
  instead of raising.
- {py:func}`~combra.metrics.compare_folders` accepts a set of steps with
  `image_metrics=True`.

### 0.16.0

A clean break: defaults and names change without aliases.

**Changed (breaking)**

- Every `plot_*` function returns its figure and no longer displays it by
  default: `show` now defaults to `False`. Pass `show=True`, or leave the figure
  as the last expression of a notebook cell.
- All plots are plotly. The beam plots of {py:mod}`combra.ellipse` and the
  crack-graph plots of {py:mod}`combra.graph` were matplotlib; those that
  returned several figures now return one multi-panel figure, with sizes in
  pixels. {py:func}`~combra.ellipse.plot_beam_compare` takes `width` and
  `height` after `indices_2` and returns its figure as `.figure`.
- {py:func}`~combra.synth.make_canvas` and {py:func}`~combra.synth.plot_pools`
  take `rng` (an integer, a NumPy `Generator` or `None`) instead of `seed`; an
  integer gives the same canvas as before.
- combra no longer prints from library code. {py:func}`~combra.metrics.compare_folders`
  logs its table at INFO on the `combra.metrics.compare` logger;
  {py:func}`~combra.metrics.print_convergence_report` still prints and also
  returns the report.
- `networkx` and `mpire` are the new `graph` extra, needed only by
  {py:mod}`combra.graph`: `pip install "combra[graph]"`.

**Added**

- Metric results are `Bunch` objects: dictionaries whose keys are also
  attributes (`metrics.compute_all_metrics(...).fid`).
- A `deprecated` decorator in `combra.utils`; `combra.image.tile_images` is
  deprecated and will be removed in 0.18.0.
- `CITATION.cff` in the combra repository, and an asv benchmark suite.

**Fixed**

- {py:func}`~combra.ellipse.plot_enclosing_ellipse` draws the contour its
  ellipse was fitted to; it drew a different one.
- {py:func}`~combra.synth.plot_pools` with eight pools or fewer is readable.

**Removed**

- The `bresenham` and `radio-beam` dependencies; the results they gave are
  unchanged.

**Internal**

- 27 private helpers are inlined or merged, comments are trimmed, and the
  docstrings of names without a reference page are shortened; the package is
  about 19% smaller. Parquet output and metric values are unchanged; nothing
  needs regenerating.

### 0.15.3

**Fixed**

- {py:func}`~combra.io.write_hparams` writes into the run's own event file.
  It went through `SummaryWriter.add_hparams`, which opens a second writer, so
  every model run directory ended with an extra `events.out.tfevents.*` without
  the run-name suffix the {doc}`models/spec` requires. A new `step` argument puts
  the metric scalars at the run's final step instead of step 0, and a non-finite
  metric is listed in the HPARAMS table without being plotted.

### 0.15.2

**Changed**

- The reference entry of `angles.vertex_angles` states the
  five P6 stages with the input, output, parameters and formula of each, as
  the `angles_v2` page (removed in 0.31.0) does. Documentation only; nothing needs
  regenerating.

### 0.15.1

**Fixed**

- **The overlay grid draws its reference curves again.**
  {py:func}`~combra.angles.build_overlay_grid` named the reference class
  `class_{key}`, the HDF5 group spelling, while the writer has resolved a
  group to the bare grain-class name since 0.11 — so the lookup matched
  nothing, every panel of {py:func}`~combra.angles.plot_overlay_grid` lost its
  reference trace, and {py:func}`~combra.metrics.compare_pairs` reported
  `MISSING in: orig` for every row. The reference class is now named exactly as
  `meta.name` carries it, and so is the `class_map` of the returned pairs.
  There is no fallback for the old spelling: a parquet written before 0.11 must
  be regenerated, while anything a 0.11-or-later sweep wrote needs no
  recomputing.

### 0.15.0

**Changed**

- **The angle method is P6 (breaking; parquets extracted before 0.15 are
  P0 and not comparable with new ones).** `angles.vertex_angles`
  takes the grey image, detects the cobalt pools itself
  (`angles.pool_mask`), locates their boundary to sub-pixel
  precision, chooses the vertices with Douglas–Peucker at `tol=1.75` and reads
  each angle from lines fitted to the boundary on either side of it. It returns
  the angles and one sub-pixel polygon per pool. `min_segment_len` is gone —
  there is no short-segment pruning — from `vertex_angles`,
  {py:meth}`~combra.data.MicrostructureDataset.generate_angles`,
  {py:func}`~combra.data.sweep_angles` and the training-loop metrics
  ({py:func}`~combra.metrics.images_to_pooled_angles`,
  {py:func}`~combra.metrics.images_to_angle_density`, `tol=1.75` by default).
  Against the exact truth of the new synthetic set P6 recovers 37% of the true
  corners with an RMS edge error of 0.67 px where P0 recovered 12% at 1.26 px,
  and finds every pool where P0's Otsu mask missed 7%; the convex mode sits
  about 15° higher than under P0, so every reference set is re-extracted. See
  the `angles_v2` page (removed in 0.31.0).
- The per-source folder suffix is `_tol{tol:g}` instead of `_msl{msl}`:
  `angles.output_directory`,
  {py:func}`~combra.angles.resolve_overlay_rows`,
  {py:func}`~combra.angles.plot_overlay_grid` and
  {py:func}`~combra.metrics.find_kimg_parquets` take the tolerance. The
  `run_meta.extraction_params` struct is `(method, angles_tol, keep_contours)`
  with `method = 'p6'`; old parquets still load. The angles image cache holds
  the grey image (cache version 4, rebuilt once); the beams cache and
  {py:func}`~combra.ellipse.fit_mvee` keep the P0 map.

**Added**

- {py:mod}`combra.synth` — generated cobalt pools with an exact
  truth, balanced to half reflex vertices in every size bin, rendered like the
  micrographs with a renderer and a generator calibrated to the real grades;
  {py:func}`~combra.synth.benchmark` scores any `image → (mask, polygons)`
  method by size on the four metrics of the extraction report's results
  (IoU per truth region, edge bias and spread, corner recovery with the angle
  error, reflex share against the truth's) plus the boundary F-score, the
  regions found and the false polygons; {py:func}`~combra.synth.plot_benchmark`
  draws them for several methods at once.
- {py:func}`~combra.angles.angle_summary` — the bimodal fit of an angle set
  with its residual and the model-free reflex, trough and needle shares;
  `angles.pool_regions` and
  `angles.extract_polygons` expose the mask and the polygons.
- `combra.experimental` — P7, the facet-based
  candidate method: gradient-located edge points and split-and-merge facets.
  Best of the three against the truth (54% of corners), slower and further
  from the two-Gaussian model on real images.
- `combra.legacy` — P0, moved verbatim: `preprocess_image`,
  `vertex_angles(prep, border_eps, tol, min_segment_len)` and the `_msl`
  folder naming, for reading and reproducing pre-0.15 results.

### 0.14.0

**Changed**

- **The mixing coefficient is reported once, under the key `pi` (breaking;
  `share1` and `share2` are gone).** The fit splits its mass between the two
  modes in the proportion $\pi$ to $1 - \pi$, and the two keys reported the
  relative error of each — but mode 2 carries $1 - \pi$, so its error is fixed
  by the first at $-\varepsilon\,\pi^{\text{ref}} / (1 - \pi^{\text{ref}})$.
  A fit whose coefficient moved from 0.70 to 0.62 reported `share1 = -0.114`
  beside `share2 = +0.267`: one number told twice.
  {py:func}`~combra.metrics.compute_all_metrics` and its siblings therefore
  return nine keys rather than ten, and
  {py:func}`~combra.metrics.gauss_relative_errors` and
  {py:func}`~combra.metrics.compute_angle_metrics` return a float where they
  returned a length-2 `share_m` array (records carry `pi_m`).

  Why `pi` and not `w`: the coefficient was written $w$ everywhere it was
  displayed, while `w1` and `w2` are the Wasserstein distances — the overlay
  plot's legend read `w₁ %` beside `W-dist`, and
  {py:func}`~combra.metrics.compare_folders` printed a `w1` column (a distance)
  next to `share1%` (a mass share). See {doc}`user_guide/angle_fit` §6.

  Stored fits are untouched: the parquet column `angles_gauss_shares`, the
  `weight` argument of `stats.truncated_bimodal_gaussian` and
  the `shares` field of `BimodalGaussianFit` keep their names, so no parquet
  needs refitting. Code that reads the metric keys does need updating — the
  model training loops log `combra_pi` where they logged `combra_share1`.

### 0.13.0

**Changed**

- **The angle fit has five parameters: one mass share replaces the two
  amplitudes (breaking).** `stats.truncated_bimodal_gaussian`
  takes `weight` (the share of mode 1) and `total` (the curve's integral over
  [0°, 360°]) instead of `amp1`, `amp2`;
  {py:func}`~combra.fitting.fit_bimodal_gaussian` fits
  `(mu1, mu2, sigma1, sigma2, weight)` with the total fixed to the histogram's
  bin width, and returns `BimodalGaussianFit(curve, mus, sigmas, shares, total)`.
  On the reference sets the fixed total moves the fitted modes by under 0.7°
  and the residual by under 2% against the six-parameter fit. Renamed with it:
  {py:func}`~combra.metrics.degenerate_fit_reason` and
  {py:func}`~combra.metrics.gauss_relative_errors` take shares, the metric keys
  `amp1`/`amp2` are `share1`/`share2` everywhere, comparison records carry
  `share_m`, and the parquet column `angles_gauss_amps` is
  `angles_gauss_shares`. See {doc}`user_guide/angle_fit` for the scheme, and
  its §4 for why the fit stays least squares on the histogram rather than
  maximum likelihood.

:::{warning}
Fits stored in angle parquets written before this release hold amplitudes
under a column that no longer exists and are not readable by the comparison
path. Refit any parquet you intend to keep — the stored densities are enough,
so no h5 access or angle re-extraction is needed.
:::

### 0.12.0

**Fixed**

- **The bimodal-Gaussian angle fit no longer loses its second mode to a
  pedestal.** {py:func}`~combra.fitting.fit_bimodal_gaussian` started from a
  fixed guess with no upper bound on `sigma`. Whenever the reflex mode was weak
  over a heavy baseline, one very wide Gaussian was a competing least-squares
  minimum and the solver took it — fitted widths of 355° and 1.0e5°, where the
  real second mode sits near 240°. It now seeds itself from the density and
  bounds `sigma` at 180°. Over 231 fits of real angle densities, degenerate
  results went from 83 to 0, 58 improved by more than 5% in residual, and none
  got worse.

- **{py:meth}`~combra.data.MicrostructureDataset.generate_angles` fits each bin
  width independently.** It used to warm-start each width from the previous
  one's solution, so one bad fit at the finest, noisiest width propagated to
  every coarser one — across the reference parquets, one bad fit became seven.

- **{py:func}`~combra.data.plot_polyamide_fractal` no longer prints a phantom
  second mode in its subplot titles.** It fitted contour fractal dimensions —
  values in [1, 2] — with the *angle* fitter, whose means are bounded to
  [0, 360], leaving the second mode free to settle far from any data. It now
  bounds every parameter to the group's own data range. A group with too few
  occupied bins to determine the six parameters is titled
  `"(too few bins to fit)"` instead of being given invented numbers.

**Changed**

- **The angle density is fitted with a model truncated to [0°, 360°]**,
  `stats.truncated_bimodal_gaussian`. All of the fitted
  probability mass now lies inside the interval the angles were measured on;
  the untruncated model leaked 46.8% and 99.75% on the worst real fits. `amps`
  is now each mode's integral over [0, 360], so `amps[i] / sum(amps)` is its
  share of the fitted mass. Truncated rather than wrapped, because a vertex
  angle is not a circular variable — see
  {doc}`user_guide/angle_fit` for the full scheme.

- {py:func}`~combra.fitting.fit_bimodal_gaussian`'s `mu1`…`amp2` arguments
  default to `None`, meaning "seed this from the data". Passing a value still
  overrides it per parameter, so existing callers are unaffected.

:::{warning}
Fits stored in angle parquets written before this release come from the
untruncated model with the old seeding and are **not** comparable with new ones.
Refit any parquet you intend to keep — the stored densities are enough, so no h5
access or angle re-extraction is needed.
:::

### 0.11.0

**Added**

- **The image-metric readers refuse incomplete generated h5s.**
  {py:func}`combra.metrics.compare_folders` and
  {py:func}`combra.metrics.all_metrics_by_sample_size` now validate every file
  they open the way the angle pipeline always has: a nonzero `missing_count` or
  an unwritten `written` slot raises {py:class}`combra.exceptions.IncompleteShardError`,
  a `class_*` group with no `images` dataset raises
  {py:class}`combra.exceptions.SchemaError`, and an unknown `format` warns. A
  crashed generation run can no longer feed zero-filled black images into
  FID / CMMD / FD-DINOv2.

- {py:func}`~combra.data.sweep_angles` accepts `force=True` to regenerate every
  parquet, overriding the skip of `N`s whose parquet already holds all requested
  steps. Without it, `force_rebuild_cache` on a complete sweep never takes
  effect — the up-to-date check returns before `generate_angles` runs.

**Changed**

- **The preprocessing median is now `cv2.medianBlur(5)`, and single-image HDF5
  reads no longer decompress a whole chunk each.** The two together make
  {py:meth}`~combra.data.MicrostructureDataset.generate_angles` about 2–4×
  faster end to end (23 s → 6 s for 3×360 images at 1024² on 18 workers), with
  the preprocessing-cache build — previously ~96% of the runtime — improved
  ~5×. The median change is visible in results: prep maps differ on ~0.4% of
  pixels and pooled angle densities shift slightly (L1 ≈ 0.085), so the prep
  cache version is bumped — caches rebuild automatically, but **parquets
  generated before this change should not be mixed with new ones** in
  fine-grained distribution comparisons. The exact disk-footprint median
  remains available via `preprocess_image(..., exact_median=True)` or any
  `disk` radius other than 3, and is itself ~32× faster than before. The read
  cache also adapts to the file's chunking: shards whose chunks exceed the
  128 MB default (e.g. 256-image shards at 512², 192 MB per chunk) previously
  re-decompressed a full chunk on every read (~307 ms per image) and now read
  from cache at ~0 ms.

- **The metric helpers pair classes by name, not by HDF5 group string.**
  {py:func}`~combra.metrics.compare_folders` used the group string both to read
  reference images and to key the image metrics it merges into parquet-derived
  records — but a parquet row names its class `Ultra_Co25` where the h5 group is
  `class_Ultra_Co25` or `class_0`. The two never matched, so `fid`, `cmmd` and
  `fd_dinov2` were computed and then dropped from every record without an error.
  Both helpers now resolve each file's classes the way the dataset loader does
  (`class_names` → per-group `class_name` → named group suffix) and match on the
  resolved name, so files that group their classes differently still pair up.

  `class_map=` remains available as a deliberate override, but it is now keyed by
  class name rather than group string — **update any mapping written as
  `{'class_0': 'class_Ultra_Co25'}`**. On
  {py:func}`~combra.metrics.all_metrics_by_sample_size` it is optional, and `ns`
  became keyword-only so an old positional call raises instead of binding a
  mapping to the sample-size sweep. An unpairable class is logged at warning
  level; nothing pairing at all raises
  {py:class}`combra.exceptions.SchemaError`.

- **The image-feature metrics ship by default.** `torch`, `torchvision`,
  `pytorch-fid` and `open-clip-torch` moved from the `metrics` extra into the core
  dependencies, so {py:func}`~combra.metrics.compute_fid`,
  {py:func}`~combra.metrics.compute_cmmd` and
  {py:func}`~combra.metrics.compute_fd_dinov2` work after a plain
  `pip install combra` rather than raising `ImportError` at the point of use. A
  default install is correspondingly larger, most of it PyTorch. The `metrics`
  extra is kept as an empty alias, so `pip install 'combra[metrics]'` — which the
  model repositories and the docs workflow ask for — continues to work unchanged.

  Environments that install a CUDA-specific PyTorch first, as the
  {doc}`model repositories <models/spec>` do, keep that build as long as it
  satisfies `torch>=2.13`.

**Fixed**

- **One rank failing during a sharded eval no longer hangs the job.**
  {py:func}`~combra.metrics.distributed.gather_generated` interleaved local
  extraction with the gathers, so a rank hitting a CUDA OOM or a cv2 error
  dropped out of the collectives while the others blocked in `gather` until the
  NCCL watchdog killed the run — a timeout, with the real error printed only on
  the rank that raised. It now extracts everything locally first, agrees through
  `all_ranks_ok`, and returns `(None, None)` on every rank when any rank failed.
  **Gate the {py:func}`~combra.metrics.distributed.distributed_metrics` call on
  `angles is not None`**: on rank 0 that is now the failure signal, and passing
  the sentinel through raises `ValueError` naming the cause.

- **An empty generated angle density no longer discards that tick's image
  metrics.** Early in training the generator produces nothing the contour
  pipeline finds vertices in, and the resulting exception took `fid`, `cmmd` and
  `fd_dinov2` down with the angle metrics — after their features had already
  been extracted at full GPU cost. The ten angle keys now come back `nan` with
  one logged warning, and the image metrics are returned as usual.

- **Corner pixels of the disk-median filter were uninitialized memory.** The
  median rank was computed from the full 29-pixel footprint, which a corner
  window never reaches, so those output pixels kept unwritten buffer contents
  and prep caches were non-deterministic at image corners. Shrunk border
  windows now take the median of the pixels they actually contain.

- **A preprocessing cache no longer outlives the HDF5 it was built from.** The
  reuse check accepted any cache whose shape and dtype read back — exactly what a
  regenerated container preserves — so rebuilding an `.h5` from new images left
  every later sweep silently measuring the previous run's pixels. A cache older
  than its source file is now rebuilt.

### 0.10.0

**Removed (breaking)**

- **`combra.data.CLASS_MAP` and the legacy index→name fallback.** A generated `.h5`
  with bare `class_0` / `class_1` groups and no `class_names` used to be resolved
  through a hard-coded table whose order was itself a guess about which training zip
  the checkpoint had seen. When the guess was wrong, every metric was silently
  attributed to the wrong grain class — a plausible number, not an error. Such a file
  now raises {py:class}`combra.exceptions.SchemaError`, naming the attributes that fix
  it. Artifacts from the standardized writers carry `class_names` and are unaffected;
  the per-call `class_map=` argument stays.

**Fixed**

- The synthetic gauss-metric suite was flaky on seeds it does not use. Tolerances are
  now set from measurement over unused seeds, and the mode assertions check the
  *direction* of the rasterisation bias rather than a symmetric window.

### 0.9.1

- `contour_fractal_dimension` could not accept the contours
  {py:func}`combra.contours.find_contours` returns. `cv2.findContours` yields
  `(N, 1, 2)`; combra flattens that to `(N, 2)`, which is also the shape the function
  documents -- but the mask builder underneath it accepted only the first, so the
  chain the API reference shows raised a `TypeError`. Found by running the docs.

### 0.9.0

**Added**

- Extraction parquets now record **which combra wrote them**. `run_meta` gained a
  `combra_version` field, alongside the `code_commit` that has always been there but
  resolves to `unknown` for a non-git install — which is how the model repos install
  combra, so cluster-produced rows previously carried no usable provenance.
- Every public callable now documents its parameters. The last 19 without numpydoc
  sections were closed, and the ratchet that tracked them is empty.

```{note}
A parquet written by 0.9.0 has a `run_meta` field that earlier files do not.
{py:func}`combra.io.load_rows` is unaffected — it reads only `meta` and
`prep_per_step` — but code reading the `run_meta` column directly with pyarrow will
find no `combra_version` key on a file written before 0.9.0.
```

### 0.8.1

- `from combra import __version__` did not type-check: `__init__.pyi` listed it in
  `__all__` without declaring it.

### 0.8.0

**Added**

- **Every run records which combra computed its metrics.**
  {py:func}`combra.io.write_hparams` stamps `combra/version` into the TensorBoard
  HPARAMS payload. Two runs weeks apart could otherwise be compared on numbers from
  different metric code while their logged provenance looked identical.
- {py:mod}`combra.metrics.distributed` — the sharded evaluation harness, moved into
  combra from the four model repos that each carried a copy. One implementation now,
  behind the `[metrics]` extra.
- {py:func}`combra.io.flatten_hparams` / {py:func}`combra.io.write_hparams` — record a
  run's configuration in TensorBoard's HPARAMS tab.
- `amp=False` on {py:func}`combra.metrics.fid_features`,
  {py:func}`combra.metrics.cmmd_features` and
  {py:func}`combra.metrics.fd_dinov2_features` — opt-in fp16 autocast, roughly 2.9×
  on the CLIP forward for a metric shift well under 0.1%.
- `strict=True` and `images=` on {py:func}`combra.metrics.self_test`, so a training
  loop can require the image-feature backends to be finite and can validate against
  its own reference batch.

**Fixed**

- The angle worker pool ran serial on most real batches (a fixed `chunksize=64`).
  7.2× at 64 images, 10.0× at 256, both measured at 512 px.
- `self_test`'s synthetic sample was too small to constrain a bimodal fit — degenerate
  on 6 of 12 seeds, passing only because its seed is hardcoded.

### 0.7.1

- {py:func}`combra.fitting.fit_bimodal_gaussian` could fit a mode outside the angle
  domain, and the gauss metrics blew up when it did.

### 0.7.0

- {py:func}`combra.metrics.angle_density_metrics_from_pooled` restored — its removal
  in 0.5.0 had silently disabled the model repos' combra metrics.
- The metrics path no longer guesses image ranges; `data_range` is explicit.

```{seealso}
The bimodal-Gaussian metrics return **signed relative errors**, not distances. They
can be negative, and they are `nan` when either fit is not two real modes — see
{py:func}`combra.metrics.gauss_density_metrics`.
```

## Migrating from 0.5 or earlier

0.6 was an API-convention release. Functions were renamed to `verb_noun` form, two
modules moved (`combra.approx` → `combra.fitting`,
`combra.mvee` → {py:mod}`combra.ellipse`), and every plotter now returns
its figure and takes `save_path=` and `show=`. There are no compatibility aliases;
the repository `CHANGELOG.md` carries the full rename table.

## Model repositories

Each fork keeps its own `CHANGELOG.md`; {doc}`models/spec` is the
convention all four implement.

| repo | current | changelog |
| --- | --- | --- |
| san-v2 | 0.9.0 | `CHANGELOG.md` in [san-v2](https://github.com/dkagramanyan/san-v2) |
| StyleSwin-v2 | 0.9.0 | `CHANGELOG.md` in [StyleSwin-v2](https://github.com/dkagramanyan/StyleSwin-v2) |
| DiffiT-v2 | 0.9.0 | `CHANGELOG.md` in [DiffiT-v2](https://github.com/dkagramanyan/DiffiT-v2) |
| EDM2-v2 | 0.9.0 | `CHANGELOG.md` in [edm2-v2](https://github.com/dkagramanyan/edm2-v2) |

**v0.9.0 (2026-11-04), all four: one run-folder layout.** Breaking for paths and flags,
not for combra (still v0.25.1). See {doc}`models/spec` §2, §3, §7, §9.

- Run folder `<id>-<model>[-<cfg>]-<dataset>-gpus<G>-batch<B>[-desc]`, now with the
  dataset (the `--data` zip name without `.zip`); default `--outdir` `./runs` in all four.
- Only the best checkpoints are kept by default: `--snapshots best|best+last|all`
  replaces `--snapshot-keep-last`, and `<run>/checkpoints/<model>-best-fid.pt`,
  `-best-fd_dinov2.pt`, `-best-cmmd.pt` replace `<model>-snapshot-<kimg>-inference.pt`
  (EDM2-v2: one file per EMA std, `…-ema0.050.pt`).
- Everything of a run is in its folder: `<run>-train.log` (was `<run>.log`), the `sh/`
  launcher's `<run>-console.log` / `.pid` (was `<repo>/logs/`), and sample grids in
  `samples/` (`reals.png`, `fakes-init.png`, `fakes-kimg<k>.png`).
- Generated `.h5` files default to `<run>-<role>.h5`, e.g. `<run>-best-fid.h5`.

Earlier cycles:
The current cycle in all four: the conda environments moved to Python 3.12 (they were
still 3.11, so `pip install -e .` could not succeed and combra was absent everywhere);
the sharded eval harness moved into combra; hyperparameters now reach TensorBoard; and
thirteen divergent scalar keys were settled against the §7 contract and pinned by a
test in each repo.

Most recently, every repo's eval path was audited for what happens when one rank
fails. The pattern found in all four — local work that can raise on a single rank,
sitting before a collective the others are already blocked in — turned single-rank
errors into NCCL watchdog timeouts that hid the real cause. combra's half is fixed in
{py:func}`~combra.metrics.distributed.gather_generated` (above); the repos' halves
were the reference-slice load in san-v2 and StyleSwin-v2, and the rank-0-only startup
raises in DiffiT-v2 and edm2. san-v2 and StyleSwin-v2 additionally reported
`Timing/eval_sec` from rank 0 alone, which desynchronized the training-stats
`all_reduce` on any multi-GPU run, and edm2 refused pre-encoded latent zips the angle
pipeline cannot read. See each repo's changelog.
