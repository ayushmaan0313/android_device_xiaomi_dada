#
# Copyright (C) 2024 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

# MIUI Camera is the only camera app. This must also be set before the first
# inherit-product so that common_mobile_full.mk skips Aperture.
PRODUCT_NO_CAMERA := true

# Inherit from products
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

# AxionOS
TARGET_DISABLE_EPPE := true
AXION_CAMERA_REAR_INFO := 50,50,50
AXION_CAMERA_FRONT_INFO := 32
AXION_PROCESSOR := Snapdragon_8_Elite

# AxionOS device features
BYPASS_CHARGE_SUPPORTED := true
HBM_SUPPORTED := true
TARGET_TOUCH_BOOST_SUPPORTED := true
HBM_NODE := framework
TARGET_DOZE_DOUBLE_TAP_PULSE_SUPPORTED := true
TARGET_DOZE_PICKUP_PULSE_SUPPORTED := true
TARGET_DOZE_TAP_PULSE_SUPPORTED := true

# Inherit some common Lineage stuff
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)

# Inherit from dada device
$(call inherit-product, device/xiaomi/dada/device.mk)

## Device identifier
PRODUCT_DEVICE := dada
PRODUCT_NAME := lineage_dada
PRODUCT_BRAND := Xiaomi
PRODUCT_MODEL := 24129PN74I
PRODUCT_MANUFACTURER := Xiaomi
PRODUCT_CHARACTERISTICS := nosdcard

PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildDesc="dada_eea-user 17 CP2A.260605.016 OS4.0.7.0.XOCEUXM release-keys"

BUILD_FINGERPRINT := Xiaomi/dada_eea/dada:17/CP2A.260605.016/OS4.0.7.0.XOCEUXM:user/release-keys

# GMS
PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

