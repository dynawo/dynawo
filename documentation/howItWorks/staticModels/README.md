<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Static models

Dynamic models do not read network files directly: they access static data through the `DataInterface`
abstraction. Each input format is an implementation of this abstraction, described in [formats/](formats/).

1. [Data interface](01_data_interface.md)
2. [Components](02_components.md)
3. [Topology](03_topology.md)
4. [Link between static and dynamic data](04_static_dynamic_link.md)
5. [Criteria](05_criteria.md)
6. [Adding an input format](06_adding_a_format.md)

Formats:

- [IIDM](formats/iidm/README.md)
