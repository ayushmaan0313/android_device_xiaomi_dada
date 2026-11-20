#
# SPDX-FileCopyrightText: The PenguinOS Project
# SPDX-License-Identifier: Apache-2.0
#
# Xiaomi 15 (dada), Snapdragon 8 Elite (SM8750, "sun").
#

DEVICE_PATH := device/xiaomi/dada
COMMON_PATH := $(DEVICE_PATH)/common
KERNEL_PATH := device/xiaomi/dada-kernel

BUILD_BROKEN_DUP_RULES := true
BUILD_BROKEN_ELF_PREBUILT_PRODUCT_COPY_FILES := true

# A/B
AB_OTA_UPDATER := true
AB_OTA_PARTITIONS += \
    boot \
    dtbo \
    init_boot \
    odm \
    product \
    recovery \
    system \
    system_dlkm \
    system_ext \
    vbmeta \
    vbmeta_system \
    vendor \
    vendor_boot \
    vendor_dlkm

# API levels: the device launched with board API 202404. The genfs labels
# follow the platform's board API (202604 on Android 17), the minimum allowed.
BOARD_SHIPPING_API_LEVEL := 202404

# Architecture
TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-2a-dotprod
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := oryon

# Bootloader / platform
TARGET_BOOTLOADER_BOARD_NAME := sun
TARGET_NO_BOOTLOADER := true
TARGET_BOARD_PLATFORM := sun
BOARD_USES_QCOM_HARDWARE := true

# Boot images (header v4, GKI)
BOARD_BOOT_HEADER_VERSION := 4
BOARD_MKBOOTIMG_ARGS += --header_version $(BOARD_BOOT_HEADER_VERSION)
BOARD_INIT_BOOT_HEADER_VERSION := 4
BOARD_MKBOOTIMG_INIT_ARGS += --header_version $(BOARD_INIT_BOOT_HEADER_VERSION)
BOARD_KERNEL_BASE := 0x00000000
BOARD_KERNEL_IMAGE_NAME := Image
BOARD_KERNEL_PAGESIZE := 4096
BOARD_KERNEL_CMDLINE := video=vfb:640x400,bpp=32,memsize=3072000
BOARD_BOOTCONFIG := \
    androidboot.hardware=qcom \
    androidboot.hypervisor.protected_vm.supported=true \
    androidboot.load_modules_parallel=true \
    androidboot.memcg=1 \
    androidboot.serialconsole=0 \
    androidboot.usbcontroller=a600000.dwc3 \
    androidboot.vendor.qspa=true
BOARD_INCLUDE_DTB_IN_BOOTIMG := true
BOARD_RAMDISK_USE_LZ4 := true
BOARD_USES_GENERIC_KERNEL_IMAGE := true

# Kernel: prebuilt GKI 6.6 (ReSukiSU + SUSFS) with the stock HyperOS modules.
# A non-empty TARGET_PREBUILT_KERNEL stops AOSPA from compiling a kernel.
TARGET_PREBUILT_KERNEL := $(KERNEL_PATH)/kernel
TARGET_KERNEL_VERSION := 6.6
BOARD_PREBUILT_DTBOIMAGE := $(KERNEL_PATH)/dtbo.img
BOARD_PREBUILT_DTBIMAGE_DIR := $(KERNEL_PATH)/dtb
TARGET_BOARD_KERNEL_HEADERS := $(KERNEL_PATH)/qcom/kernel-headers
BOARD_VENDOR_RAMDISK_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load))
BOARD_VENDOR_RAMDISK_RECOVERY_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load.recovery))
BOARD_VENDOR_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_dlkm/modules.load))
DADA_KERNEL_MODULES_VERSION := 6.6.118-android15-8-g0908354dac1b-ab16143355-4k

# Partitions
BOARD_USES_METADATA_PARTITION := true
BOARD_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_DTBOIMG_PARTITION_SIZE := 25165824
BOARD_INIT_BOOT_IMAGE_PARTITION_SIZE := 8388608
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 104857600
BOARD_VENDOR_BOOTIMAGE_PARTITION_SIZE := 100663296

BOARD_SUPER_PARTITION_SIZE := 11811160064
BOARD_SUPER_PARTITION_GROUPS := qti_dynamic_partitions
BOARD_QTI_DYNAMIC_PARTITIONS_SIZE := 11809841488
BOARD_QTI_DYNAMIC_PARTITIONS_PARTITION_LIST := odm product system system_dlkm system_ext vendor vendor_dlkm

DADA_LOGICAL_PARTITIONS := $(call to-upper, $(BOARD_QTI_DYNAMIC_PARTITIONS_PARTITION_LIST))
$(foreach p, $(DADA_LOGICAL_PARTITIONS), $(eval BOARD_$(p)IMAGE_FILE_SYSTEM_TYPE := ext4))
$(foreach p, $(DADA_LOGICAL_PARTITIONS), $(eval TARGET_COPY_OUT_$(p) := $(call to-lower, $(p))))

TARGET_USERIMAGES_USE_EXT4 := true
TARGET_USERIMAGES_USE_F2FS := true

# Recovery
BOARD_EXCLUDE_KERNEL_FROM_RECOVERY_IMAGE := true
# A/B: the OTA writes recovery_a/recovery_b directly, so no recovery-from-boot
# patch is needed. Without this the build wants one, made with imgdiff, which
# this Android 17 tree no longer ships.
BOARD_USES_FULL_RECOVERY_IMAGE := true
TARGET_RECOVERY_FSTAB := $(COMMON_PATH)/rootdir/etc/fstab.qcom
TARGET_RECOVERY_PIXEL_FORMAT := RGBX_8888

# Display
TARGET_SCREEN_DENSITY := 520
# The CAF sm8750 display HAL: composer3 V3 (Android 17 interfaces) and the
# Xiaomi panel size report. LineageOS sets the composer version in its common
# QCOM config; AOSPA does not.
$(call soong_config_set,qtidisplay,composer_version,v3_3)
$(call soong_config_set,qtidisplay,panel_dimensions_in_tenth_mm,true)

# Xiaomi display features (dual ambient light sensors, CWB) and the stock
# allocator, which shares the stock camera stack's private gralloc ABI.
# Signal the sensor hub on every frame so the under-display light sensor can
# sample (display-core xiaomi_rgb_notifier, needs vendor.display.enable_cwb_notify_sensor=1).
$(call soong_config_set,qtidisplay,xiaomi_rgb_notifier,true)
$(call soong_config_set,xiaomi_display,dual_als_fusion,true)
$(call soong_config_set,qtidisplay,prebuilt_allocator,true)

# Fingerprint: dada's qcom_us backend implements Xiaomi's V2 legacy ABI.
$(call soong_config_set,XIAOMI_BIOMETRICS_FINGERPRINT,IMPL_VER,V2)

# Filesystem
TARGET_FS_CONFIG_GEN := $(COMMON_PATH)/configs/config.fs

# Properties
TARGET_ODM_PROP += $(COMMON_PATH)/configs/properties/odm.prop $(DEVICE_PATH)/configs/properties/odm.prop
TARGET_PRODUCT_PROP += $(COMMON_PATH)/configs/properties/product.prop
TARGET_SYSTEM_PROP += $(COMMON_PATH)/configs/properties/system.prop
TARGET_SYSTEM_EXT_PROP += $(COMMON_PATH)/configs/properties/system_ext.prop
TARGET_VENDOR_PROP += $(COMMON_PATH)/configs/properties/vendor.prop

# RIL
ENABLE_VENDOR_RIL_SERVICE := true

# UFS tools use the bsg interface (no scsi/ufs/ioctl.h in GKI headers)
$(call soong_config_set,ufsbsg,ufsframework,bsg)

# Security patch levels
BOOT_SECURITY_PATCH := $(PLATFORM_SECURITY_PATCH)
VENDOR_SECURITY_PATCH := $(PLATFORM_SECURITY_PATCH)

# SELinux (QTI vendor policy as in the AOSPA celerity trees)
TARGET_EXCLUDE_QCOM_SEPOLICY := true
include device/qcom/sepolicy_vndr/SEPolicy.mk
include device/qcom/common/sepolicy/SEPolicy.mk
BOARD_VENDOR_SEPOLICY_DIRS += \
    $(COMMON_PATH)/sepolicy/vendor \
    $(DEVICE_PATH)/sepolicy/vendor
# diag-router policy for user builds; userdebug/eng get it from the CAF test policy.
ifeq ($(TARGET_BUILD_VARIANT),user)
BOARD_VENDOR_SEPOLICY_DIRS += $(COMMON_PATH)/sepolicy/diag
endif
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/private
SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/public

# Verified boot
BOARD_AVB_ENABLE := true
BOARD_AVB_MAKE_VBMETA_IMAGE_ARGS += --flags 3
BOARD_MOVE_GSI_AVB_KEYS_TO_VENDOR_BOOT := true
BOARD_AVB_BOOT_KEY_PATH := external/avb/test/data/testkey_rsa4096.pem
BOARD_AVB_BOOT_ALGORITHM := SHA256_RSA4096
BOARD_AVB_BOOT_ROLLBACK_INDEX := $(PLATFORM_SECURITY_PATCH_TIMESTAMP)
BOARD_AVB_BOOT_ROLLBACK_INDEX_LOCATION := 3
BOARD_AVB_RECOVERY_KEY_PATH := external/avb/test/data/testkey_rsa2048.pem
BOARD_AVB_RECOVERY_ALGORITHM := SHA256_RSA2048
BOARD_AVB_RECOVERY_ROLLBACK_INDEX := $(PLATFORM_SECURITY_PATCH_TIMESTAMP)
BOARD_AVB_RECOVERY_ROLLBACK_INDEX_LOCATION := 1
BOARD_AVB_VBMETA_SYSTEM := system system_dlkm system_ext product
BOARD_AVB_VBMETA_SYSTEM_ALGORITHM := SHA256_RSA4096
BOARD_AVB_VBMETA_SYSTEM_KEY_PATH := external/avb/test/data/testkey_rsa4096.pem
BOARD_AVB_VBMETA_SYSTEM_ROLLBACK_INDEX := $(PLATFORM_SECURITY_PATCH_TIMESTAMP)
BOARD_AVB_VBMETA_SYSTEM_ROLLBACK_INDEX_LOCATION := 2

# VINTF
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE := \
    $(COMMON_PATH)/configs/vintf/compatibility_matrix.xiaomi.xml \
    vendor/qcom/opensource/core-utils/vendor_framework_compatibility_matrix.xml
DEVICE_MATRIX_FILE := \
    $(COMMON_PATH)/configs/vintf/compatibility_matrix.xml \
    $(COMMON_PATH)/configs/vintf/compatibility_matrix_aidl.xml
DEVICE_MANIFEST_SKUS := sun
DEVICE_MANIFEST_SUN_FILES := \
    $(COMMON_PATH)/configs/vintf/manifest_audio.xml \
    $(COMMON_PATH)/configs/vintf/manifest_xiaomi.xml \
    $(COMMON_PATH)/configs/vintf/manifest_sun.xml \
    $(COMMON_PATH)/configs/vintf/dms-service.xml

# Wi-Fi: driver, supplicant/hostapd libraries and state control come from the
# QTI wlan component (device/qcom/common/vendor/wlan/qti-wlan.mk), which names
# lib_driver_cmd_qcwcn by its full Soong path. Only what it does not set:
CONFIG_IEEE80211AX := true
WIFI_HIDL_FEATURE_DUAL_INTERFACE := true

# Proprietary files
include vendor/xiaomi/dada/BoardConfigVendor.mk

# MIUI Camera
include device/xiaomi/dada-miuicamera/BoardConfig.mk
