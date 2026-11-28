# Design provenance

The pinhole geometry and Python generator were developed for Tilman Julian Rauh with AI assistance on 26 November 2026. They are an original parametric construction for this project, not an imported third-party CAD mesh. Public trial-lens dimensions informed the design. This provenance statement does not establish clinical performance or a freedom-to-operate conclusion.

The 38 mm frame format and nominal 1.25 mm aperture were informed by the [OCULUS product reference](https://www.oculus.de/de/produkt/lochblende-125-mm-tl/). A 37.9 mm outside diameter was selected with reference to the 38 mm +0/−0.2 mm rim dimensions in ISO 9801:2009, section 4.3.2. That dimensional reference is not a claim of full ISO compliance. The standard itself is not redistributed: https://www.iso.org/standard/52492.html.

The rim, membrane, grip and chamfers are project design choices. The generator uses a portable preview-font fallback. Version 0.1.0 adds an output-directory option and derives nominal diameter fields from the geometry parameters; the nominal model is unchanged from the initial manufacturing design.

Original source and geometric exports are released under CERN-OHL-S-2.0. Original prose, reports and illustrations are released under CC-BY-SA-4.0. NumPy and Pillow are external dependencies installed separately, under their respective terms. System fonts may be used when generating a preview, but no font files are distributed.

Digital reports describe computations, not independent review or physical measurements. The original toolpath report relates to an identified machine file that is not redistributed. No OEM-derived slicer projects, printer macros or firmware are included. No patient information is part of this release.

Future contributions should record author, date, source version, dependencies and borrowed material with its licence. AI-assisted contributions should receive the same design and evidence review as other contributions.
