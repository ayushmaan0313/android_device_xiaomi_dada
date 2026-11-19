/*
 * Copyright (C) 2020 The LineageOS Project
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package org.lineageos.settings.thermal;

import android.app.ActivityTaskManager;
import android.app.ActivityTaskManager.RootTaskInfo;
import android.app.IActivityTaskManager;
import android.app.Service;
import android.app.TaskStackListener;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.res.Configuration;
import android.database.ContentObserver;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.os.UserHandle;
import android.provider.Settings;
import android.os.IBinder;
import android.os.RemoteException;
import android.util.Log;

public class ThermalService extends Service {

    private static final String TAG = "ThermalService";
    private static final boolean DEBUG = false;

    // Sent by GameSpace when its Touch boost tile changes persist.sys.touchboost_enable.
    // The receiver only re-reads that system-only property, so a spoofed broadcast
    // cannot turn anything on.
    private static final String ACTION_TOUCH_BOOST_CHANGED =
            "com.android.axion.gamespace.action.TOUCH_BOOST_CHANGED";

    private final Handler mHandler = new Handler(Looper.getMainLooper());

    private final BroadcastReceiver mTouchBoostReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            setThermalProfile();
        }
    };

    private final ContentObserver mGamingModeObserver = new ContentObserver(mHandler) {
        @Override
        public void onChange(boolean selfChange, Uri uri) {
            setThermalProfile();
        }
    };

    private boolean mScreenOn = true;
    private String mCurrentApp = "";
    private ThermalUtils mThermalUtils;

    private IActivityTaskManager mActivityTaskManager;

    private BroadcastReceiver mIntentReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            switch (intent.getAction()) {
                case Intent.ACTION_SCREEN_OFF:
                    mScreenOn = false;
                    setThermalProfile();
                    break;
                case Intent.ACTION_SCREEN_ON:
                    mScreenOn = true;
                    setThermalProfile();
                    break;
            }
        }
    };

    @Override
    public void onCreate() {
        if (DEBUG) Log.d(TAG, "Creating service");
        try {
            mActivityTaskManager = ActivityTaskManager.getService();
            mActivityTaskManager.registerTaskStackListener(mTaskListener);
        } catch (RemoteException e) {
            // Do nothing
        }
        mThermalUtils = new ThermalUtils(this);
        registerReceiver();
        super.onCreate();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (DEBUG) Log.d(TAG, "Starting service");
        return START_STICKY;
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        mThermalUtils.updateTouchRotation();
    }

    private void registerReceiver() {
        IntentFilter filter = new IntentFilter();
        filter.addAction(Intent.ACTION_SCREEN_OFF);
        filter.addAction(Intent.ACTION_SCREEN_ON);
        this.registerReceiver(mIntentReceiver, filter, Context.RECEIVER_NOT_EXPORTED);
        this.registerReceiver(mTouchBoostReceiver,
                new IntentFilter(ACTION_TOUCH_BOOST_CHANGED), Context.RECEIVER_EXPORTED);
        getContentResolver().registerContentObserver(
                Settings.Secure.getUriFor(ThermalUtils.KEY_GAMING_MODE_ACTIVE), false,
                mGamingModeObserver, UserHandle.USER_ALL);
    }

    private void setThermalProfile() {
        if (mScreenOn) {
            mThermalUtils.setThermalProfile(mCurrentApp);
        } else {
            mThermalUtils.setDefaultThermalProfile();
            mThermalUtils.resetTouchModes();
        }
    }

    private final TaskStackListener mTaskListener = new TaskStackListener() {
        @Override
        public void onTaskStackChanged() {
            try {
                final RootTaskInfo info = mActivityTaskManager.getFocusedRootTaskInfo();
                if (info == null || info.topActivity == null) {
                    return;
                }

                String foregroundApp = info.topActivity.getPackageName();
                if (!foregroundApp.equals(mCurrentApp)) {
                    mCurrentApp = foregroundApp;
                    setThermalProfile();
                }
            } catch (Exception e) {}
        }
    };
}
