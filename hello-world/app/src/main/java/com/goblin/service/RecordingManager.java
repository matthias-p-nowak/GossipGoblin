package com.example.goblin.service;

import android.util.Log;

/**
 * Manages recording sessions: threshold-crossing capture, concatenated audio files,
 * companion timing metadata, and the recording directory hierarchy.
 */
public class RecordingManager {
    private static final String TAG = "RecordingManager";
    private static final float PRE_BUFFER_SECONDS = 0.5f;
    private static final float HOLD_AFTER_SECONDS = 0.5f;

    /**
     * Captures a recording session with threshold-crossing logic.
     * @param session The recording session to update
     * @return true if a new segment was captured
     */
    public boolean captureSegment(RecordingSession session) {
        float currentLevel = getCurrentLevel();
        boolean crossedThreshold = currentLevel >= THRESHOLD_DB;

        if (crossedThreshold && !session.hasThresholdTrigger()) {
            // New segment triggered by threshold crossing
            session.setThresholdTrigger(true);
            Log.d(TAG, "New recording segment triggered at level: " + currentLevel);
            return true;
        }

        return false;
    }

    /**
     * Returns the concatenated audio data for a session.
     */
    public float[] getAudioData(RecordingSession session) {
        return session.getAudioData();
    }

    /**
     * Creates the recording directory hierarchy:
     * Recordings/YYYY/MM/DD/<session-start-timestamp>.<audio-ext>
     * and <session-start-timestamp>.<metadata-ext>
     */
    public String getRecordingPath(String sessionStartTimestamp, String audioExt) {
        return "Recordings/" + sessionStartTimestamp + "/" + sessionStartTimestamp + "." + audioExt;
    }

    /**
     * Creates the companion metadata file path.
     */
    public String getMetadataPath(String sessionStartTimestamp) {
        return "Recordings/" + sessionStartTimestamp + "/metadata_" + sessionStartTimestamp + ".json";
    }

    private float getCurrentLevel() {
        // Placeholder: returns simulated level value
        return 15.0f;
    }
}
