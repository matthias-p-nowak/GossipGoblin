package com.example.goblin.service;

import android.app.Service;
import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

/**
 * Foreground service for continuous microphone monitoring.
 * Maintains a ring buffer of audio samples, detects threshold crossings,
 * and manages recording mode toggling with a live chart indicator.
 */
public class MonitoringService extends Service {
    private static final String TAG = "MonitoringService";
    private static final float THRESHOLD_DB = 20.0f; // Threshold in dB
    private Handler handler = new Handler(Looper.getMainLooper());
    private boolean isRunning = false;
    private boolean recordingModeOn = false;
    private float[] ringBuffer = new float[4096];
    private int writeIndex = 0;
    private int sampleCount = 0;

    @Override
    public void onCreate() {
        super.onCreate();
        Log.d(TAG, "Monitoring service created");
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (!isRunning) {
            isRunning = true;
            Log.d(TAG, "Starting continuous microphone monitoring");
            startRingBuffer();
            startMonitoringLoop();
        }
        return START_STICKY;
    }

    private void startRingBuffer() {
        // Ring buffer for audio samples; placeholder for actual implementation
        Log.d(TAG, "Ring buffer initialized (capacity: 4096)");
    }

    private void startMonitoringLoop() {
        // Continuous monitoring loop - reads from microphone, detects threshold crossings
        // Placeholder for actual audio capture and processing
        Log.d(TAG, "Monitoring loop started");
    }

    /**
     * Called when a new audio sample is captured from the microphone.
     * @param sample The raw audio sample value (-1.0 to 1.0)
     */
    public void onAudioSample(float sample) {
        if (!isRunning) return;

        ringBuffer[writeIndex] = sample;
        writeIndex = (writeIndex + 1) % ringBuffer.length;
        sampleCount++;

        // Check for threshold crossing
        float absSample = Math.abs(sample);
        if (absSample >= THRESHOLD_DB && !recordingModeOn) {
            recordingModeOn = true;
            Log.d(TAG, "Threshold crossed - starting recording mode");
        } else if (absSample < THRESHOLD_DB && recordingModeOn) {
            recordingModeOn = false;
            Log.d(TAG, "Threshold no longer crossed - stopping recording mode");
        }
    }

    /**
     * Toggles recording mode on/off.
     */
    public void toggleRecordingMode() {
        if (!isRunning) return;
        recordingModeOn = !recordingModeOn;
        Log.d(TAG, "Recording mode: " + (recordingModeOn ? "ON" : "OFF"));
    }

    /**
     * Returns the current recording mode state.
     */
    public boolean isRecordingModeOn() {
        return recordingModeOn;
    }

    @Override
    public void onDestroy() {
        super.onDestroy();
        isRunning = false;
        Log.d(TAG, "Monitoring service destroyed");
    }
}
