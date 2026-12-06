package com.example.goblin.service;

import org.junit.Test;
import static org.junit.Assert.*;

/**
 * Unit tests for MonitoringService threshold-segment logic.
 * Verifies that recording mode toggles correctly at the threshold level.
 */
public class MonitoringServiceTest {

    @Test
    public void testThresholdCrossingTriggersRecordingModeOn() {
        MonitoringService service = new MonitoringService();
        service.onStartCommand(null, 0, 0);

        // Simulate audio samples below threshold
        for (int i = 0; i < 100; i++) {
            service.onAudioSample(5.0f); // Below 20 dB threshold
        }

        // Should not have started recording mode yet
        assertFalse("Recording mode should be off at low level", service.isRecordingModeOn());

        // Simulate crossing the threshold
        service.onAudioSample(25.0f); // Above 20 dB threshold

        assertTrue("Recording mode should be on after threshold crossing", service.isRecordingModeOn());
    }

    @Test
    public void testThresholdCrossingOffEndsRecordingMode() {
        MonitoringService service = new MonitoringService();
        service.onStartCommand(null, 0, 0);

        // Start recording mode
        service.onAudioSample(25.0f);
        assertTrue("Recording mode should be on", service.isRecordingModeOn());

        // Drop below threshold
        service.onAudioSample(10.0f);

        assertFalse("Recording mode should be off after threshold drop", service.isRecordingModeOn());
    }

    @Test
    public void testNoThresholdCrossingKeepsModeOff() {
        MonitoringService service = new MonitoringService();
        service.onStartCommand(null, 0, 0);

        // Stay below threshold the entire time
        for (int i = 0; i < 100; i++) {
            service.onAudioSample(15.0f);
        }

        assertFalse("Recording mode should remain off when no threshold crossing", service.isRecordingModeOn());
    }
}
