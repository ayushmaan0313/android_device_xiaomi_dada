#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

# Lunaris AOSP flags
WITH_GMS := true
TARGET_CUSTOM_UDFPS := true
USE_REALITY_ENGINE := true
BYPASS_CHARGE_SUPPORTED := true
TARGET_OPTIMIZED_DEXOPT := true
SURFACE_FLINGER_BOOST := true
$(call soong_config_set,surfaceflinger,frame_rate_category_high,120)
$(call soong_config_set,surfaceflinger,frame_rate_category_min,60)

# Inherit some common Lineage / Lunaris stuff.
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)

# Inherit from dada device
$(call inherit-product, device/xiaomi/dada/device.mk)

# tarostream-6.12.121 enables CONFIG_SYSVIPC (DroidSpaces containers)
PRODUCT_OTA_ENFORCE_VINTF_KERNEL_REQUIREMENTS := false

PRODUCT_NAME := lineage_dada
PRODUCT_DEVICE := dada
PRODUCT_MANUFACTURER := Xiaomi
PRODUCT_BRAND := Xiaomi
PRODUCT_MODEL := 24129PN74G

PRODUCT_SYSTEM_NAME := dada_eea
PRODUCT_SYSTEM_DEVICE := dada

PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildDesc="dada_eea-user 16 BP4A.251205.006 OS4.0.8.0.XOCEUXM release-keys" \
    DeviceName=$(PRODUCT_SYSTEM_DEVICE) \
    DeviceProduct=$(PRODUCT_SYSTEM_NAME)

PRODUCT_GMS_CLIENTID_BASE := android-xiaomi
