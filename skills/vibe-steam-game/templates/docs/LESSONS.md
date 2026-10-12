# Lessons

One line per lesson: what went wrong → the rule we follow now. Read this at the start of every session. Carry the general ones forward into your next project.

- (example) Enemy fell through the floor after the Jolt switch → always give CharacterBody3D a CollisionShape3D with margin ≥ 0.04.
- (example) Imported village kit was 100× too big → fix scale in the .glb import settings (root_scale), never with node scale.
- (example) Director prefers dusk lighting warmer than default → DirectionalLight3D color ~ #ffd2a0, energy 0.8.
