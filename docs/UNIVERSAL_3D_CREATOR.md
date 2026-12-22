# ASTRA Universal 3D Creator — Initial implementation

This branch adds an offline, dependency-free procedural mesh foundation. It makes no network calls, downloads no models, opens no local HTTP server, and requires no GPU. It exports OBJ and binary glTF 2.0 (GLB).

Presets: cube/box, sphere, human, robot, animal/quadruped, car/vehicle, tree/plant, house/building, cylinder, and cone. Quality profiles (low/medium/high) control bounded tessellation. The mesh API provides validation, transforms, and mesh combination.

Usage:
- astra create-3d --type human --quality low --format glb --output ./human.glb
- astra create-3d --type car --quality medium --format obj --output ./car.obj
- python -m astra.creator3d --type robot --output ./robot.glb

Architecture:
- mesh.py: immutable mesh structure, primitive generators, transforms, bounded validation.
- generators.py: composable procedural presets.
- exporters.py: standard-library OBJ and GLB 2.0 writers with positions, normals, indices, and a default PBR material.
- __main__.py: standalone CLI.

Resource controls: no runtime network, no GPU, bounded primitive tessellation, finite-coordinate/index validation, vertex ceiling, and on-demand generation.

Explicit limitations: this is a procedural low-poly asset creator, not a general-purpose sculpting application or neural text-to-3D model. Human/animal/vehicle presets are geometric assemblies, not production anatomical topology. Interactive viewport/editor, texture painting, UV tools, arbitrary natural-language scene parsing, image-to-3D, retopology, production rigging/skin weights, animation authoring, physics, Android certification, and ASTRA agent-tool registration remain pending. Do not represent these as delivered.

Local verification: 17 unit tests passed. GLB smoke tests for human, robot, animal, car, tree, and house loaded successfully with the independent trimesh reader in the development environment. This does not replace target Android testing or full agent integration.
