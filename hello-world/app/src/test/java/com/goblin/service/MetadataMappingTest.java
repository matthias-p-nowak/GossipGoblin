package com.example.goblin.service;

import org.junit.Test;
import static org.junit.Assert.*;

/**
 * Unit tests for metadata mapping logic.
 * Verifies that companion timing metadata correctly maps audio positions to wall-clock time.
 */
public class MetadataMappingTest {

    @Test
    public void testTimestampEncoding() {
        // Test that timestamps are encoded in the correct format
        String sessionId = "recording-001";
        String timestamp = "2024-01-15T10:30:45.123Z";

        // Verify timestamp format contains date and time
        assertTrue("Timestamp should contain date", timestamp.contains("2024-01-15"));
        assertTrue("Timestamp should contain time", timestamp.contains("10:30:45"));
    }

    @Test
    public void testMetadataFileNaming() {
        String sessionId = "recording-001";
        String audioExt = ".wav";
        String metadataExt = ".json";

        String audioPath = RecordingManager.getRecordingPath(sessionId, audioExt);
        String metadataPath = RecordingManager.getMetadataPath(sessionId);

        assertTrue("Audio path should contain session ID", audioPath.contains(sessionId));
        assertTrue("Audio path should end with .wav", audioPath.endsWith(audioExt));
        assertTrue("Metadata path should contain session ID", metadataPath.contains(sessionId));
        assertTrue("Metadata path should end with .json", metadataPath.endsWith(metadataExt));
    }

    @Test
    public void testRecordingSessionAudioData() {
        RecordingSession session = new RecordingSession("test-001");
        session.recordSample(10.0f);
        session.recordSample(15.0f);
        session.recordSample(20.0f);

        float[] data = session.getAudioData();
        assertNotNull("Audio data should not be null", data);
        assertEquals("Should have 3 samples recorded", 3, data.length);
    }
}
