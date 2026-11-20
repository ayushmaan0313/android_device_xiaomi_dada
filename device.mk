#
# SPDX-FileCopyrightText: The PenguinOS Project
# SPDX-License-Identifier: Apache-2.0
#

LOCAL_PATH := device/xiaomi/dada

# Platform. device/qcom/common reads this during product configuration, before
# BoardConfig.mk, so it is set here as well.
TARGET_BOARD_PLATFORM := sun

# Kernel: our prebuilt GKI layout is handled in this tree (see BoardConfig.mk),
# so QCOM common's kernel-platform.mk, which expects device/qcom/sun-kernel with
# Image, System.map and dtbs/, stays out.
TARGET_USES_KERNEL_PLATFORM := false

# Virtual A/B
$(call inherit-product, $(SRC_TARGET_DIR)/product/virtual_ab_ota/android_t_baseline.mk)
PRODUCT_VIRTUAL_AB_COMPRESSION_METHOD := lz4

AB_OTA_POSTINSTALL_CONFIG += \
    RUN_POSTINSTALL_system=true \
    POSTINSTALL_PATH_system=system/bin/otapreopt_script \
    FILESYSTEM_TYPE_system=ext4 \
    POSTINSTALL_OPTIONAL_system=true

AB_OTA_POSTINSTALL_CONFIG += \
    RUN_POSTINSTALL_vendor=true \
    POSTINSTALL_PATH_vendor=bin/checkpoint_gc \
    FILESYSTEM_TYPE_vendor=ext4 \
    POSTINSTALL_OPTIONAL_vendor=true

PRODUCT_PACKAGES += \
    checkpoint_gc \
    otapreopt_script

# API levels (shipped with Android 15)
PRODUCT_SHIPPING_API_LEVEL := 35

# Boot control
PRODUCT_PACKAGES += \
    android.hardware.boot-service.qti \
    android.hardware.boot-service.qti.recovery

# Dynamic partitions
PRODUCT_USE_DYNAMIC_PARTITIONS := true

# Fastbootd
PRODUCT_PACKAGES += \
    android.hardware.fastboot-service.example_recovery

# fstab
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/rootdir/etc/fstab.qcom:$(TARGET_COPY_OUT_VENDOR)/etc/fstab.qcom \
    $(LOCAL_PATH)/rootdir/etc/fstab.qcom:$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk/fstab.qcom

# Kernel (prebuilt GKI) and modules
DADA_KERNEL_PATH := device/xiaomi/dada-kernel
PRODUCT_COPY_FILES += \
    $(DADA_KERNEL_PATH)/kernel:kernel \
    $(call find-copy-subdir-files,*,$(DADA_KERNEL_PATH)/vendor_dlkm/,$(TARGET_COPY_OUT_VENDOR_DLKM)/lib/modules) \
    $(call find-copy-subdir-files,*,$(DADA_KERNEL_PATH)/vendor_ramdisk/,$(TARGET_COPY_OUT_VENDOR_RAMDISK)/lib/modules) \
    $(call find-copy-subdir-files,*,$(DADA_KERNEL_PATH)/system_dlkm_flatten/,$(TARGET_COPY_OUT_SYSTEM_DLKM)/flatten/lib/modules) \
    $(call find-copy-subdir-files,*,$(DADA_KERNEL_PATH)/system_dlkm/,$(TARGET_COPY_OUT_SYSTEM_DLKM)/lib/modules/6.6.118-android15-8-g0908354dac1b-ab16143355-4k)

# Ramdisk
$(call inherit-product, $(SRC_TARGET_DIR)/product/generic_ramdisk.mk)

# QTI common components (as in the AOSPA celerity trees). No audio: the stock
# HyperOS audio stack ships from the vendor blobs; the CAF audio HAL source
# does not implement Android 17's audio.core V4.
TARGET_COMMON_QTI_COMPONENTS := \
    alarm \
    av \
    bt \
    display \
    gps \
    overlay \
    perf \
    telephony \
    usb \
    wfd \
    wlan

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH)

# Storage
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)

# Update engine
PRODUCT_PACKAGES += \
    update_engine \
    update_engine_sideload \
    update_verifier

# Proprietary files (HyperOS OS4.0.7.0)
$(call inherit-product, vendor/xiaomi/dada/dada-vendor.mk)
