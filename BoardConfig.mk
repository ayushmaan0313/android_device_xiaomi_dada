#
# Copyright (C) 2024 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

DEVICE_PATH := device/xiaomi/dada
KERNEL_PATH := $(DEVICE_PATH)-kernel

# Inherit from sm8750-common
$(call soong_config_set,qtidisplay,panel_dimensions_in_tenth_mm,true)

include device/xiaomi/sm8750-common/BoardConfigCommon.mk

# Display
TARGET_SCREEN_DENSITY := 520

SOONG_CONFIG_NAMESPACES += xiaomi_display
SOONG_CONFIG_xiaomi_display += \
    cwb_notify_sensor \
    dual_als_fusion
SOONG_CONFIG_xiaomi_display_cwb_notify_sensor := true
SOONG_CONFIG_xiaomi_display_dual_als_fusion := true

SOONG_CONFIG_qtidisplay += prebuilt_allocator
SOONG_CONFIG_qtidisplay_prebuilt_allocator := true

# Dtb/o
BOARD_PREBUILT_DTBOIMAGE := $(KERNEL_PATH)/dtbo.img
BOARD_PREBUILT_DTBIMAGE_DIR := $(KERNEL_PATH)/dtb

TARGET_NO_KERNEL_OVERRIDE := true
TARGET_KERNEL_SOURCE := $(KERNEL_PATH)/kernel-headers
PRODUCT_COPY_FILES += \
    $(KERNEL_PATH)/kernel:kernel

# Kernel modules
BOARD_VENDOR_RAMDISK_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load))
BOARD_VENDOR_RAMDISK_RECOVERY_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load.recovery))
BOARD_VENDOR_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_dlkm/modules.load))

PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/vendor_dlkm/,$(TARGET_COPY_OUT_VENDOR_DLKM)/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/vendor_ramdisk/,$(TARGET_COPY_OUT_VENDOR_RAMDISK)/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/system_dlkm_flatten/,$(TARGET_COPY_OUT_SYSTEM_DLKM)/flatten/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/system_dlkm/,$(TARGET_COPY_OUT_SYSTEM_DLKM)/lib/modules/6.6.118-android15-8-g0908354dac1b-ab16143355-4k)

# Properties
TARGET_ODM_PROP += $(DEVICE_PATH)/configs/properties/odm.prop

# SELinux
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/private
SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/public
BOARD_VENDOR_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/vendor

# Inherit from the proprietary version
include vendor/xiaomi/dada/BoardConfigVendor.mk

# MIUI Camera
-include device/xiaomi/dada-miuicamera/BoardConfig.mk

# Firmware
-include vendor/xiaomi/dada-firmware/BoardConfigVendor.mk

# Firmware (HyperOS OS4.0.7.0, vendor/xiaomi/dada-firmware): written by the A/B
# payload to the inactive slot along with the ROM, like an official OTA, so a
# failed update leaves the other slot's firmware untouched. modemfirmware and
# countrycode are region specific and deliberately not shipped. Only enabled
# when the images are present, so a tree without them still builds a valid OTA.
DADA_FIRMWARE_PARTITIONS :=     abl aop aop_config bluetooth cpucp cpucp_dtb devcfg dsp featenabler hyp     idmanager imagefv keymaster modem multiimgqti pdp pdp_cdb pvmfw qupfw shrm     soccp_dcd soccp_debug spuservice tz uefi uefisecapp xbl xbl_config xbl_ramdump
ifneq ($(wildcard vendor/xiaomi/dada-firmware/radio/xbl.img),)
AB_OTA_PARTITIONS += $(DADA_FIRMWARE_PARTITIONS)
endif
