#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-FileCopyrightText: The PenguinOS Project
# SPDX-License-Identifier: Apache-2.0
#
# Blob list and fixups ported from the AxionOS dada trees (sm8750-common + dada,
# HyperOS OS4.0.7.0), merged for this single-tree AOSPA device. Dropped from
# AxionOS: its Android 16 workarounds for these Android 17 blobs
# (lower_min_sdk, libdmabufheap_shim, libcxx_shim) and the MIUI Camera module.

from os import path

import extract_utils.tools

from extract_utils.fixups import flatten_fixups
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils.utils import run_cmd

# The QTI repos in AOSPA are not Soong namespaces, so only this tree is imported.
namespace_imports = [
    'device/xiaomi/dada',
    'hardware/xiaomi',
]


# ---- sm8750-common ----

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}-{partition}' if partition == 'vendor' else None

def lib_fixup_qcc_partition(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'system_ext' else None

common_lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    # libc++_shared and libmialgo ship as blob modules, so their users keep them
    # in shared_libs (Soong's prebuilt ELF check needs every DT_NEEDED there).
    'libaudioserviceexampleimpl': lib_fixup_remove,
    (
        'vendor.qti.qccsyshal_aidl-V1-ndk',
        'vendor.qti.qccvndhal_aidl-V1-ndk',
    ): lib_fixup_qcc_partition,
}


common_blob_fixups: blob_fixups_user_type = {
    (
        'vendor/bin/hw/vendor.qti.media.c2@1.0-service',
        'vendor/bin/hw/vendor.qti.media.c2audio@1.0-service',
    ): blob_fixup()
        # The services allocate ComponentStore themselves with the Android 15
        # size (0x150). The class built from source is 0x160 bytes.
        .sig_replace('00 2A 80 52 ?? ?? 00 94 E1 23 00 91 F4 03 00 AA', '00 2C 80 52'),
    # AOSP does not ship Xiaomi's ODM audio module configuration. Carry its
    # four-microphone input layout into the extracted vendor configuration so
    # OZO spatial recording can open a genuine four-channel capture stream.
    'vendor/etc/audio/audio_module_config_primary.xml': blob_fixup()
        .regex_replace(
            r'(mixPort name="primary_in"[^>]*>\s*<profile[^>]*channelLayouts=")LAYOUT_MONO LAYOUT_STEREO LAYOUT_FRONT_BACK("[^>]*/>)',
            r'\1LAYOUT_MONO LAYOUT_STEREO LAYOUT_FRONT_BACK LAYOUT_2POINT0POINT2\2',
        ),
    # The framework consumes IVibrator/default. Xiaomi's stock service uses
    # the undeclared "vibratorfeature" instance even though it implements the
    # standard IVibrator interface, so align its registration with our VINTF
    # manifest while preserving the complete proprietary haptics HAL.
    'odm/bin/hw/vendor.xiaomi.hardware.vibratorfeature.service': blob_fixup()
        .binary_regex_replace(
            b'/vibratorfeature',
            b'/default\x00\x00\x00\x00\x00\x00\x00\x00',
        ),
    'odm/etc/init/vendor.xiaomi.hw.touchfeature-service.rc': blob_fixup()
        .regex_replace(
            r'(service touch-kmsg-init-sh .*\n    class main\n)',
            r'\1    user system\n'
        ),
    'vendor/etc/init/audiohalservice_qti.rc': blob_fixup()
        .regex_replace(
            r'(service set_diag_state /vendor/bin/set_diag_state\n)',
            r'\1    user system\n    group system\n'
        ),
    (
        'vendor/lib64/libwfdmmsrc_proprietary.so',
    ): blob_fixup()
        .replace_needed(
            'android.media.audio.common.types-V2-ndk.so', 
            'android.media.audio.common.types-V3-ndk.so'
        ),
     (
       'vendor/lib64/libsxrservice.so'
     ): blob_fixup()
        .replace_needed(
            'android.hardware.common-V2-ndk_platform.so',
            'android.hardware.common-V2-ndk.so'
        ),
    (
        'vendor/lib64/libqti-perfd.so',
    ): blob_fixup()
        .replace_needed('vendor.qti.hardware.display.config-V5-ndk.so', 'vendor.qti.hardware.display.config-V12-ndk.so'),
    (
        'system_ext/lib64/vendor.qti.hardware.qccsyshal@1.2-halimpl.so',
    ): blob_fixup()
        .replace_needed('libprotobuf-cpp-full-6.33.5.so', 'libprotobuf-cpp-qccx.so'),
    (
        'system_ext/lib64/libprotobuf-cpp-qccx.so',
    ): blob_fixup()
        .fix_soname(),
    (
        'vendor/lib64/libapengine.so',
    ): blob_fixup()
        .replace_needed('vendor.qti.hardware.display.config-V5-ndk.so', 'vendor.qti.hardware.display.config-V12-ndk.so')
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v34.so'
        ),
     (
       'odm/bin/hw/vendor.xiaomi.hw.touchfeature-service',
       'odm/lib64/hw/displayfeature.default.so',
       'odm/lib64/libadaptivehdr.so',
       'odm/lib64/libcolortempmode.so',
       'odm/lib64/libdynamicelvss.so',
       'odm/lib64/libdither.so',
       'odm/lib64/libflatmode.so',
       'odm/lib64/libhistprocess.so',
       'odm/lib64/libmiBrightness.so',
       'odm/lib64/libmiSensorCtrl.so',
       'odm/lib64/libpaperMode.so',
       'odm/lib64/librhytheyecare.so',
       'odm/lib64/libsdr2hdr.so',
       'odm/lib64/libsre.so',
       'odm/lib64/libtruetone.so',
       'odm/lib64/libvideomode.so',
       'vendor/lib64/libgnss.so',
     ): blob_fixup()
        .replace_needed(
            'android.hardware.sensors-V2-ndk.so',
            'android.hardware.sensors-V3-ndk.so'
        ),
     (
       'odm/lib64/hw/displayfeature.default.so',
     ): blob_fixup()
        .replace_needed(
            'android.hardware.sensors-V2-ndk.so',
            'android.hardware.sensors-V3-ndk.so'
        )
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v34.so'
        ),
    (
       'vendor/bin/hw/vendor.qti.hardware.display.composer-service',
    ): blob_fixup()
        .replace_needed(
            'vendor.qti.hardware.display.composer3-V1-ndk.so',
            'vendor.qti.hardware.display.composer3-V3-ndk.so'
        )
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v34.so'
        ),
    (
       'vendor/lib64/libqcodec2_core.so',
    ): blob_fixup()
        .replace_needed(
            'android.hardware.graphics.common-V5-ndk.so',
            'android.hardware.graphics.common-V7-ndk.so'
        )
        .add_needed('libcodec2_shim.so'),
     (
       'odm/bin/hw/vendor.xiaomi.sensor.citsensorservice.aidl',
     ): blob_fixup()
        .replace_needed(
            'android.hardware.graphics.common-V5-ndk.so',
            'android.hardware.graphics.common-V7-ndk.so'
        )
        .replace_needed(
            'android.hardware.sensors-V2-ndk.so',
            'android.hardware.sensors-V3-ndk.so'
        )
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v34.so'
        )
        .add_needed('libcitsensorservice_shim.so'),
     (
       'odm/lib64/libmiXmlParser.so',
       'vendor/bin/hw/audiohalservice.qti',
       'vendor/bin/poweropt-service',
       'vendor/lib64/libaodoptfeature.so',
       'vendor/lib64/libaudiocloudctrl.so',
       'vendor/lib64/libcamerapoweroptfeature.so',
       'vendor/lib64/libgamepoweroptfeature.so',
       'vendor/lib64/liblearningmodule.so',
       'vendor/lib64/liboffscreenpoweroptfeature.so',
       'vendor/lib64/libpowercallback.so',
       'vendor/lib64/libpowercore.so',
       'vendor/lib64/libpsmoptfeature.so',
       'vendor/lib64/libsdmclient.so',
       'vendor/lib64/libstandbyfeature.so',
       'vendor/lib64/libvideooptfeature.so',
     ): blob_fixup()
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v34.so'
        ),
    (
        'vendor/lib64/libVoiceSdk.so',
        'vendor/lib64/libcapiv2uvvendor.so',
        'vendor/lib64/liblistensoundmodel2vendor.so',
    ): blob_fixup()
        .replace_needed('libtensorflowlite_c.so', 'libtensorflowlite_c_vendor.so'),
    'vendor/lib64/libtensorflowlite_c_vendor.so': blob_fixup()
        .fix_soname(),
}  # fmt: skip



# ---- dada ----

CAMERA_STOCK_RUNPATH = '/vendor/lib64/camera-stock'
THERMAL_AES_KEY = 'thermalopenssl.h'.encode().hex()

CAMERA_STOCK_LIBRARIES = (
    'android.hardware.graphics.allocator-V2-ndk.so',
    'android.hardware.graphics.allocator@2.0.so',
    'android.hardware.graphics.allocator@3.0.so',
    'android.hardware.graphics.allocator@4.0.so',
    'android.hardware.graphics.common@1.0.so',
    'android.hardware.graphics.common@1.1.so',
    'android.hardware.graphics.common@1.2.so',
    'android.hardware.graphics.mapper@2.0.so',
    'android.hardware.graphics.mapper@2.1.so',
    'android.hardware.graphics.mapper@3.0.so',
    'android.hardware.graphics.mapper@4.0.so',
    'libcamera_metadata.so',
    'libcutils.so',
    'libdisplaydebug.so',
    'libdmabufheap.so',
    'libgralloc.qti.so',
    'libgralloccore.so',
    'libgralloctypes.so',
    'libgrallocutils.so',
    'libhardware.so',
    'libhidlbase.so',
    'libhidltransport.so',
    'libmapperutils.so',
    'libui.so',
    'libutils.so',
)

# OS3.0.6.0 camera blobs load allocator AIDL V1 at runtime alongside V2.
# Keep the stock V1 library as a copy rule, but omit it from Soong's link
# graph because Soong rejects two versions of one AIDL interface in a module.
dada_lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'android.hardware.graphics.allocator-V1-ndk',
        'android.hardware.sensors-V2-ndk',
    ): lib_fixup_remove,
}


def set_camera_stock_runpath(ctx, file, file_path, *args, **kwargs):
    run_cmd(
        [
            extract_utils.tools.patchelf_version_path_map[
                extract_utils.tools.DEFAULT_PATCHELF_VERSION
            ],
            '--set-rpath',
            CAMERA_STOCK_RUNPATH,
            file_path,
        ]
    )


def camera_stock_executable_fixup():
    fixup = blob_fixup().call(
        set_camera_stock_runpath,
        need_tmp_dir=False,
    )

    for library in CAMERA_STOCK_LIBRARIES:
        fixup.add_needed(library)

    return fixup


def tune_thermal_charging(ctx, file, file_path, *args, tmp_dir=None, **kwargs):
    assert tmp_dir is not None

    decrypted_path = path.join(tmp_dir, 'thermal-normal.conf')
    cipher_args = [
        'openssl',
        'enc',
        '-aes-128-cbc',
        '-K',
        THERMAL_AES_KEY,
        '-iv',
        THERMAL_AES_KEY,
    ]

    run_cmd(cipher_args + ['-d', '-in', file_path, '-out', decrypted_path])

    with open(decrypted_path, encoding='utf-8') as thermal_file:
        config = thermal_file.read()

    # Only tune thermal_fcc_override (SIC-BAT). CPU/GPU clock limits and their
    # thermal thresholds remain identical to the stock regional configuration.
    replacements = {
        (
            'trig\t15000\t33000\t35500\t38500\t40500\t42000\t45500\t'
            '46000\t46500'
        ): (
            'trig\t15000\t33000\t38000\t39500\t41000\t42500\t44000\t'
            '45000\t46000\t46500'
        ),
        (
            'clr\t14000\t34000\t35200\t38000\t40000\t41700\t45000\t'
            '45500\t46000'
        ): (
            'clr\t14000\t34000\t37500\t39000\t40500\t42000\t43500\t'
            '44500\t45500\t46000'
        ),
        (
            'target\t0\t35000\t37300\t39500\t41500\t44000\t45500\t'
            '46000\t46500'
        ): (
            'target\t0\t35000\t41000\t42000\t43000\t44000\t44000\t'
            '45000\t46000\t46500'
        ),
        (
            'ks\t0\t0\t6650000\t6650000\t6650000\t6650000\t'
            '6650000\t6650000\t6650000'
        ): (
            'ks\t0\t0\t6650000\t6650000\t6650000\t6650000\t'
            '6650000\t6650000\t6650000\t6650000'
        ),
        (
            'ki\t0\t0\t100000\t100000\t100000\t100000\t100000\t'
            '100000\t100000'
        ): (
            'ki\t0\t0\t100000\t100000\t100000\t100000\t100000\t'
            '100000\t100000\t100000'
        ),
        (
            'kc\t0\t0\t800000\t500000\t500000\t500000\t500000\t'
            '500000\t500000'
        ): (
            'kc\t0\t0\t800000\t500000\t500000\t500000\t500000\t'
            '500000\t500000\t500000'
        ),
        (
            'max\t15600\t15600\t13500\t8000\t6000\t4500\t1000\t500\t'
            '300'
        ): (
            'max\t15600\t15600\t13500\t10000\t8000\t6000\t4000\t2000\t'
            '500\t300'
        ),
        (
            'min\t15600\t15600\t4500\t5000\t4000\t2500\t1000\t500\t'
            '300'
        ): (
            'min\t15600\t15600\t8000\t7000\t5000\t3500\t2500\t1200\t'
            '500\t300'
        ),
    }

    for old, new in replacements.items():
        if config.count(old) != 1:
            raise ValueError(f'Unexpected thermal charging contents: {old}')
        config = config.replace(old, new)

    with open(decrypted_path, 'w', encoding='utf-8', newline='') as thermal_file:
        thermal_file.write(config)

    run_cmd(cipher_args + ['-e', '-in', decrypted_path, '-out', file_path])


dada_blob_fixups: blob_fixups_user_type = {
    (
        'odm/etc/thermal-gl-normal.conf',
        'odm/etc/thermal-ind-normal.conf',
        'odm/etc/thermal-normal.conf',
    ): blob_fixup().call(tune_thermal_charging),
    'odm/bin/hw/vendor.qti.camera.provider-service_64': camera_stock_executable_fixup(),
    # HyperOS suspends the face/QR AON pipelines before opening the full camera.
    # AOSP has no client for that handoff, so the pipelines retain SensorHw 1/2
    # and prevent Cinematic mode from reserving its reference-frame pipeline.
    # This is separate from SAT wide-always-on, which remains enabled below in
    # the stock configuration and is used for camera quality and lens switching.
    # NOTE: the replacement for this file is not implemented yet, so this stays
    # a no-op fixup (the stock file is copied verbatim).
    'odm/etc/camera/camxoverridesettings.txt': blob_fixup(),
    # Xiaomi's super-night formatters route their destinations through a
    # compiler-generated sprintf helper. Convert the helpers to the ordinary
    # vsnprintf ABI. Preserve known destination sizes and use two bytes for the
    # one-character decrypt-dump formatter whose compiler object size is -1.
    # This keeps the complete decrypt and imaging paths while bounding their
    # diagnostic strings.
    #
    # MI_SN_Init copies a packed 64-byte initializer whose first compiler
    # object is only 22 bytes. __strncpy_chk2 treats that first object's bound
    # as the bound of the packed initializer and aborts before the copy. Keep
    # the original 64-byte copy (the following bytes contain fields consumed
    # by the parser) while routing it through the ordinary strncpy entry point.
    'odm/lib64/libmi_supernight_raw.so': blob_fixup()
        .sig_replace('18 78 08 94 F8 07 40 91', 'E4 78 08 94 F8 07 40 91')
        .sig_replace(
            'E8 03 02 AA E2 03 01 AA A4 43 01 D1 E1 03 1F 2A '
            'A9 83 1F F8 A9 83 00 91 AD B3 3E A9 E3 03 08 AA '
            'A9 AB 3D A9 60 05 40 AD A0 87 3D AD 38 79 08 94',
            '48 00 80 52 3F 00 00 F1 A3 43 01 D1 21 50 88 9A '
            'A9 83 1F F8 A9 83 00 91 AD B3 3E A9 1F 20 03 D5 '
            'A9 AB 3D A9 60 05 40 AD A0 87 3D AD 24 7A 08 94',
        )
        .sig_replace(
            'E8 03 02 AA E2 03 01 AA A4 43 01 D1 E1 03 1F 2A '
            'A9 83 1F F8 A9 83 00 91 AD B3 3E A9 E3 03 08 AA '
            'A9 AB 3D A9 60 05 40 AD A0 87 3D AD A4 76 08 94',
            '48 00 80 52 3F 00 00 F1 A3 43 01 D1 21 50 88 9A '
            'A9 83 1F F8 A9 83 00 91 AD B3 3E A9 1F 20 03 D5 '
            'A9 AB 3D A9 60 05 40 AD A0 87 3D AD 90 77 08 94',
        ),
    # alCFR_Run invalidates its instance when processing fails. Closing that
    # stale handle aborts in libmorpho_Depurple, while merely skipping cleanup
    # leaves Depurple stuck in its initialized state and degrades later frames.
    # Preserve the tuning allocation, mark the instance uninitialized, and let
    # the existing reference-count path recreate it on the next request.
    'odm/lib64/camera/plugins/com.xiaomi.plugin.depurple.so': blob_fixup()
        .sig_replace(
            'E0 03 13 AA 65 04 00 94 60 82 01 91 5D 04 00 94',
            'E0 03 13 AA 7F A2 00 B9 60 82 01 91 5D 04 00 94',
        ),
    'vendor/bin/hw/vendor.qti.hardware.display.allocator-service': camera_stock_executable_fixup(),
    (
        'odm/etc/camera/motiontuning.xml',
        'odm/etc/camera/snsc_bokeh_motiontuning.xml',
        'odm/etc/camera/snsc_enhance_motiontuning.xml',
        'odm/etc/camera/snsc_noface_motiontuning.xml',
        'odm/etc/camera/enhance_motiontuning.xml',
        'odm/etc/camera/snsc_motiontuning.xml'
    ): blob_fixup()
        .regex_replace('xml=version', 'xml version'),
    (
    'vendor/lib64/libcameraopt.so',
    ): blob_fixup().add_needed('libprocessgroup_shim.so'),
    (
        'odm/lib64/libMiEmojiEffect.so',
        'odm/lib64/libMiVideoFilter.so',
        'odm/lib64/libAncHumanPreviewBokeh.so',
        'odm/lib64/libTrueSight.so',
        'odm/lib64/libwa_widelens_undistort.so',
        'odm/lib64/libMiPhotoFilter.so'
    ): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lockPlanes')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_isSupported'),
    (
       'vendor/lib64/vendor.xiaomi.hardware.camera.injection-V1-ndk.so',
       'vendor/lib64/vendor.xiaomi.hardware.camera.injection-client.so',
       'vendor/lib64/vendor.xiaomi.hardware.camera.injection-service.so',
    ): blob_fixup()
        .replace_needed(
            'android.hardware.camera.device-V1-ndk.so',
            'android.hardware.camera.device-V2-ndk.so'
        ),
    (
        'vendor/lib64/libjpegdecoder_dada.so',
        'vendor/lib64/libjpegencoder_dada.so',
    ): blob_fixup()
        .fix_soname(),
    'vendor/lib64/libultrahdr_dada.so': blob_fixup()
        .replace_needed(
            'libjpegencoder.so',
            'libjpegencoder_dada.so'
        )
        .replace_needed(
            'libjpegdecoder.so',
            'libjpegdecoder_dada.so'
        )
        .fix_soname(),
    ('odm/lib64/camera/plugins/com.xiaomi.plugin.jpegrAggr.so', 'odm/lib64/camera/plugins/com.xiaomi.plugin.gainmap.so'): blob_fixup()
        .replace_needed(
            'libultrahdr.so',
            'libultrahdr_dada.so'
        ),
    (
        'vendor/lib64/libcamera2ndk_vendor.so',
    ): blob_fixup()
        .replace_needed('android.frameworks.cameraservice.device-V2-ndk.so', 'android.frameworks.cameraservice.device-V3-ndk.so')
        .replace_needed('android.frameworks.cameraservice.service-V2-ndk.so', 'android.frameworks.cameraservice.service-V3-ndk.so'),
    'product/app/IFAAServiceStock/IFAAServiceStock.apk': blob_fixup()
        .apktool_patch('blob-patches/IFAAServiceStock'),
}



# ---- Android 17 additions ----

extra_blob_fixups: blob_fixups_user_type = {
    'vendor/etc/seccomp_policy/gnss@2.0-qsap-location.policy': blob_fixup()
        .add_line_if_missing('sched_get_priority_min: 1')
        .add_line_if_missing('sched_get_priority_max: 1'),
}  # fmt: skip

lib_fixups: lib_fixups_user_type = {
    **common_lib_fixups,
    **dada_lib_fixups,
}

# ---- Xiaomi audio AIDL chain (generated from OS4.0.7.0) ----

# Xiaomi built these against their snapshot of android.media.audio.common.types
# V6, still the unfrozen `current` in Android 17 source, so the stock audio
# stack ships and links Xiaomi's copies under a _prebuilt name.
XIAOMI_AUDIO_AIDL = (
    'android.hardware.audio.core-V2-ndk',
    'android.hardware.audio.core.sounddose-V2-ndk',
    'android.hardware.audio.effect-V2-ndk',
    'android.hardware.bluetooth.audio-V4-ndk',
    'android.hardware.bluetooth.audio-impl',
    'android.media.audio.common.types-V6-ndk',
    'libaudio_aidl_conversion_common_ndk',
    'libbluetooth_audio_session_aidl',
)

xiaomi_audio_aidl_users = {
    'vendor/lib64/android.hardware.audio.core-V2-ndk_prebuilt.so': ('android.hardware.audio.core.sounddose-V2-ndk', 'android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/android.hardware.audio.core.sounddose-V2-ndk_prebuilt.so': ('android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/android.hardware.audio.effect-V2-ndk_prebuilt.so': ('android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/android.hardware.bluetooth.audio-impl_prebuilt.so': ('android.hardware.bluetooth.audio-V4-ndk', 'libbluetooth_audio_session_aidl',),
    'vendor/lib64/btaudio_offload_if.so': ('android.hardware.bluetooth.audio-V4-ndk',),
    'vendor/lib64/hw/android.hardware.bluetooth.audio-impl-qti.so': ('android.hardware.bluetooth.audio-V4-ndk',),
    'vendor/lib64/hw/android.hardware.bluetooth.audio_sw.so': ('android.hardware.audio.core-V2-ndk', 'android.hardware.bluetooth.audio-V4-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/hw/libaudiocorehal.default.so': ('android.hardware.audio.core-V2-ndk',),
    'vendor/lib64/hw/libaudiocorehal.qti.so': ('android.hardware.audio.core-V2-ndk', 'android.hardware.audio.effect-V2-ndk',),
    'vendor/lib64/hw/libaudioeffecthal.qti.so': ('android.hardware.audio.effect-V2-ndk',),
    'vendor/lib64/libaudio_aidl_conversion_common_ndk_prebuilt.so': ('android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/libaudioplatformconverter.qti.so': ('android.hardware.audio.core-V2-ndk',),
    'vendor/lib64/libaudioserviceexampleimpl.so': ('android.hardware.audio.core-V2-ndk', 'android.hardware.audio.core.sounddose-V2-ndk', 'android.hardware.bluetooth.audio-V4-ndk', 'android.hardware.bluetooth.audio-impl', 'android.media.audio.common.types-V6-ndk', 'libaudio_aidl_conversion_common_ndk', 'libbluetooth_audio_session_aidl',),
    'vendor/lib64/libbluetooth_audio_session_aidl_prebuilt.so': ('android.hardware.bluetooth.audio-V4-ndk',),
    'vendor/lib64/libbluetooth_audio_session_aidl_qti.so': ('android.hardware.bluetooth.audio-V4-ndk',),
    'vendor/lib64/libqtigefar.so': ('android.hardware.audio.core-V2-ndk',),
    'vendor/lib64/libswspatializeraidl_ext.so': ('android.hardware.audio.effect-V2-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/libwfdmmsrc_proprietary.so': ('android.hardware.audio.core-V2-ndk',),
    'vendor/lib64/soundfx/libbundleaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libdlbvolaidl.so': ('android.hardware.audio.effect-V2-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libdownmixaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/soundfx/libdynamicsprocessingaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/soundfx/libhwdapaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libloudnessenhanceraidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/soundfx/libmiwndnsprocessingaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libozoaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libqcompostprocbundle.so': ('android.hardware.audio.effect-V2-ndk',),
    'vendor/lib64/soundfx/libqcomvisualizer.so': ('android.hardware.audio.effect-V2-ndk',),
    'vendor/lib64/soundfx/libqcomvoiceprocessing.so': ('android.hardware.audio.effect-V2-ndk',),
    'vendor/lib64/soundfx/libquasar.so': ('android.hardware.audio.effect-V2-ndk',),
    'vendor/lib64/soundfx/libreverbaidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/soundfx/libspatializeraidl.so': ('android.hardware.audio.core-V2-ndk', 'android.hardware.audio.effect-V2-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libswgamedapaidl.so': ('android.hardware.audio.effect-V2-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libswspatializeraidl.so': ('android.hardware.audio.effect-V2-ndk', 'libaudio_aidl_conversion_common_ndk',),
    'vendor/lib64/soundfx/libvisualizeraidl.so': ('android.hardware.audio.effect-V2-ndk', 'android.media.audio.common.types-V6-ndk',),
    'vendor/lib64/soundfx/libvolumelistener.so': ('android.hardware.audio.effect-V2-ndk',),
}



def xiaomi_audio_aidl_blob_fixups() -> blob_fixups_user_type:
    fixups: blob_fixups_user_type = {}
    for file, libs in xiaomi_audio_aidl_users.items():
        fixup = blob_fixup()
        for lib in libs:
            fixup.replace_needed(f'{lib}.so', f'{lib}_prebuilt.so')
        fixups[file] = fixup
    return fixups


# Merge per file (a plain {**a, **b} would let a later key replace an earlier one).
blob_fixups: blob_fixups_user_type = {}
for part in (
    common_blob_fixups,
    dada_blob_fixups,
    extra_blob_fixups,
    xiaomi_audio_aidl_blob_fixups(),
):
    for file, fixup in flatten_fixups(part).items():
        if file in blob_fixups:
            blob_fixups[file].merge(fixup)
        else:
            blob_fixups[file] = fixup

module = ExtractUtilsModule(
    'dada',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    check_elf=True,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
