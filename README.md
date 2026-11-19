# PenguinOS (AOSPA celerity) device tree for the Xiaomi 15 (dada)

Snapdragon 8 Elite (SM8750, "sun"). Lunch target: `aospa_dada-userdebug`.

Product file: `vendor/aospa/products/dada/aospa_dada.mk` (+ `beans.xml`, which
pulls the sun vendor HALs through `platforms/sun.xml`; sync with
`python3 vendor/aospa/build/tools/barista.py aospa_dada`).

Kernel: prebuilt GKI 6.6.118 with ReSukiSU + SUSFS and the stock HyperOS
modules, in `device/xiaomi/dada-kernel`.

Status: Phase 1 skeleton (board config, partitions, boot images, kernel).
Vendor blobs (Phase 2) and init / HAL bring-up (Phase 3) are not done yet.
