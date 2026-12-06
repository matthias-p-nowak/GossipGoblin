package com.example.goblin.service;

import android.util.Log;

/**
 * Manages a single recording session.
 * Handles threshold-crossing capture, concatenated audio file creation,
 * and companion timing metadata.
 */
public class RecordingSession {
    private static final String TAG = "RecordingSession";
    private String sessionId;
    private float[] samples;
    private int sampleCount;
    private long startTimeMs;
    private boolean hasThresholdTrigger = false;

    public RecordingSession(String sessionId) {
        this.sessionId = sessionId;
        this.samples = new float[0];
        this.sampleCount = 0;
        this.startTimeMs = System.currentTimeMillis();
        this.hasThresholdTrigger = false;
    }

    /**
     * Records a new audio sample into the session.
     */
    public void recordSample(float sample) {
        if (samples.length == 0) {
            samples = new float[1];
        } else {
            float[] newBuffer = new float[samples.length + 1];
            System.arraycopy(samples, 0, newBuffer, 0, samples.length);
            newBuffer[samples.length] = sample;
            samples = newBuffer;
        }
        sampleCount++;
    }

    /**
     * Returns the concatenated audio data for this session.
     */
    public float[] getAudioData() {
        return samples.clone();
    }

    /**
     * Indicates whether this session was triggered by a threshold crossing.
     */
    public boolean hasThresholdTrigger() {
        return hasThresholdTrigger;
    }

    /**
     * Sets the threshold trigger flag.
     */
    public void setThresholdTrigger(boolean triggered) {
        this.hasThresholdTrigger = triggered;
    }

    /**
     * Returns the session start time in milliseconds.
     */
    public long getStartTimeMs() {
        return startTimeMs;
    }
}
