# Local layered animation and effects

## Rigid multi-layer photo-motion

Use source-preserving 2.5D compositing, not blanket image stretching. Derive transparent foreground mattes from manually traced regions, existing person segmentation or GrabCut; inspect edges and reconstruct clean background plates where motion reveals hidden pixels.

Blender pattern:
- Background z=0, constrained wrist/hand above it, held rigid object above hand, separate near fingers and foreground rim above object.
- Keep sleeve anchored and hand/object rigid through movement; pinned mesh shape keys deform only necessary forearm regions. Use a real local pivot for finger opening.
- At release, evaluate the held object's world transform. Preserve world pose through parent switch, then animate gravity/damping/tumble without altering shape. Use correct foreground occlusion and darkening in a cavity rather than abrupt disappearance.
- Use straight alpha and appropriate emission/transparency shader for stacked RGBA layers. A tested Cycles CPU setup with max_bounces=0 needed transparent_max_bounces=10 for five layers. Verify your actual Blender version and render engine. Emission protects source art from unwanted relighting; inspect color management.
- Evaluate dependency graph at contact/release frames and measure hand drift and held slip in image-space pixels. Inspect edges and avoid duplicate subjects or float. Store original assets, clean plates, mattes and motion parameters.

## Face and mouth animation

Animate where it serves the shot. For dialogue use an authorized, compatible portrait rig or timed phoneme/viseme-controlled mouth shapes. Word timestamps alone are insufficient for lip sync. Anchor the original face; protect eyes, nose, texture, proportions and identity. Keep motion restrained and synchronized. Inspect decoded frames for eye changes, gaze, blinks, expressions and mouth movement.

Do not morph eye whites, stretch limbs or attach a slipping shoe/hand. Local source-preserving patches may be better than wide neural interpolation. Narrated films needn't make depicted people mouth the narrator's words.

## Atmosphere and camera

Move smoke, water, rain, light and particles separately. Use a protected foreground/person matte so atmosphere behind the subject stays behind them. If smoke is baked in, isolate/estimate its contribution and advect it, or reconstruct a clean plate; do not double opacity with another cloud. Preserve rigid architectural details and continuity.

Motivate camera moves with action: establishing drift, reaction push, gentle follow or hard cut. A still pause may be the right dramatic or comic beat. Keep important subjects and captions inside intended framing. Don't claim fully animated walking from a static pose.

## Compute-light output

Preview a short representative scene, render per-shot or stream frames to FFmpeg to avoid huge caches. Encode SDR Rec.709 H.264/AAC where appropriate. Verify actual available encoders/filters; VideoToolbox is optional on macOS and software encode is portable. Use native resolution when possible; upscaling cannot restore missing face detail.

One heavy process at a time on a memory-constrained machine. Cache by version, monitor disk/memory, do not interrupt active jobs. Technical validation does not certify realistic movement or accurate lips; inspect and report trade-offs honestly.
