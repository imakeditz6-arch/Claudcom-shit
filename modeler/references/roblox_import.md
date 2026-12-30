# From the file into Roblox

1. Roblox Studio (computer) > Home > **Import 3D** > choose `NAME.fbx` (textures are inside) or `NAME.glb` > Import.
2. Scale: the files are made in studs. If the preview in the importer shows another size, set the scale unit to Stud (or change the scale until the height is the one that was printed).
3. Buildings: select all MeshParts, Anchored = on. For walls and doors with holes set `CollisionFidelity = PreciseConvexDecomposition`, for leaves and small things `CanCollide = off`.
4. Windows and lamps: parts named `Glow_...` and `Neon_...` get `Material = Neon`, parts named `Glass...` get `Material = Glass` and `Transparency = 0.6`.
5. Monsters: import `NAME.fbx` with Rig type = Custom. Open the Animation Editor on it > ... > Import > From FBX > choose a file from `moves/`, then publish and copy the animation id. Play it with `humanoid_or_AnimationController:LoadAnimation(anim)`. Parts called `*_Fur` need `DoubleSided = on` and a SurfaceAppearance with AlphaMode = Transparency.
6. Hair: add an Attachment called `HairAttachment` in the hair and put it in an Accessory, or weld it to the head.
7. Characters: 15 MeshParts with R15 joints; import with Rig type = R15.

Without a computer Roblox Studio is not available. For videos the `.glb` can be opened in phone apps that show 3D files, and the preview picture shows the model right away. Things that were not tested in Roblox Studio should be called "checked in Blender".

Selling hair or clothes on the Marketplace has extra rules (triangle limits, attachments, ID check); look them up on create.roblox.com before promising anything.
