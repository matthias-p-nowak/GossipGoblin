package com.example.goblin.ui;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.util.AttributeSet;
import android.view.View;

/**
 * Custom view that displays a continuously scrolling live audio level chart.
 * Includes threshold line, toggle recording mode indicator, and rotating indicator.
 */
public class LevelChartView extends View {
    private float[] levels = new float[100];
    private int writeIndex = 0;
    private boolean recordingModeOn = false;
    private float thresholdLevel = 20.0f; // dB

    public LevelChartView(Context context) {
        super(context);
    }

    public LevelChartView(Context context, AttributeSet attrs) {
        super(context, attrs);
    }

    public LevelChartView(Context context, AttributeSet attrs, int defStyleAttr) {
        super(context, attrs, defStyleAttr);
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        // Draw the level chart - placeholder for actual chart rendering
        // The chart will display continuous audio level vs time
    }

    /**
     * Updates the chart with a new level value.
     */
    public void updateLevel(float value) {
        levels[writeIndex] = value;
        writeIndex = (writeIndex + 1) % levels.length;
        invalidate();
    }

    /**
     * Sets the recording mode state.
     */
    public void setRecordingMode(boolean on) {
        this.recordingModeOn = on;
        invalidate();
    }

    /**
     * Sets the threshold level for the chart display.
     */
    public void setThreshold(float levelDb) {
        this.thresholdLevel = levelDb;
        invalidate();
    }
}
