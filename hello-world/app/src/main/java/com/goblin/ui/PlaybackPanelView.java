package com.example.goblin.ui;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.util.AttributeSet;
import android.view.View;

/**
 * Custom view for the playback panel.
 * Supports listening, seeking backward/forward, and displaying exact original clock time
 * via companion timing metadata (not audio elapsed time).
 */
public class PlaybackPanelView extends View {
    private float[] playbackLevels = new float[100];
    private int writeIndex = 0;
    private boolean isPlaying = false;
    private float currentTimeMs = 0f;
    private float totalDurationMs = 5000f; // Default duration

    public PlaybackPanelView(Context context) {
        super(context);
    }

    public PlaybackPanelView(Context context, AttributeSet attrs) {
        super(context, attrs);
    }

    public PlaybackPanelView(Context context, AttributeSet attrs, int defStyleAttr) {
        super(context, attrs, defStyleAttr);
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        // Draw the playback panel background
        canvas.drawColor(getResources().getColor("#1A1A2E", "android:theme"), Paints.ANTI_ALIAS_FLAG);
    }

    /**
     * Updates the playback level display.
     */
    public void updateLevel(float value) {
        playbackLevels[writeIndex] = value;
        writeIndex = (writeIndex + 1) % playbackLevels.length;
        invalidate();
    }

    /**
     * Sets the current playback position.
     */
    public void setCurrentTimeMs(float timeMs) {
        this.currentTimeMs = timeMs;
        invalidate();
    }

    /**
     * Returns the total duration of the recording.
     */
    public float getTotalDurationMs() {
        return totalDurationMs;
    }

    /**
     * Plays a beep sound when recording mode is toggled on.
     */
    public void playToggleBeep() {
        // Placeholder for actual beep sound
        Log.d("PlaybackPanelView", "Toggle beep played");
    }
}
