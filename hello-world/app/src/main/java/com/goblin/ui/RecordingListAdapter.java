package com.example.goblin.ui;

import android.content.Context;
import android.util.AttributeSet;
import android.view.View;
import android.widget.BaseAdapter;
import android.widget.ListView;

import java.util.List;

/**
 * Adapter for the recordings list view.
 * Displays sessions sorted by hour/minute with selection state.
 */
public class RecordingListAdapter extends BaseAdapter {
    private Context context;
    private List<RecordingItem> items;

    public static class RecordingItem {
        public final String sessionId;
        public final long startTimeMs;
        public final float startLevelDb;
        public final boolean hasThresholdTrigger;
        public final boolean isSelected;

        public RecordingItem(String sessionId, long startTimeMs, float startLevelDb,
                             boolean hasThresholdTrigger, boolean isSelected) {
            this.sessionId = sessionId;
            this.startTimeMs = startTimeMs;
            this.startLevelDb = startLevelDb;
            this.hasThresholdTrigger = hasThresholdTrigger;
            this.isSelected = isSelected;
        }
    }

    public RecordingListAdapter(Context context, List<RecordingItem> items) {
        this.context = context;
        this.items = items;
    }

    @Override
    public int getCount() {
        return items.size();
    }

    @Override
    public Object getItem(int position) {
        return items.get(position);
    }

    @Override
    public long getItemId(int position) {
        return items.get(position).sessionId.hashCode();
    }

    @Override
    public int getViewType(int position) {
        return items.get(position).isSelected ? 1 : 0;
    }

    @Override
    public View getView(int position, View convertView, ViewGroup parent) {
        if (convertView == null || convertView == null) {
            convertView = new View(context);
            convertView.setLayout(new android.widget.LinearLayout.LayoutParams(
                android.widget.LinearLayout.LayoutParams.MATCH_PARENT,
                android.widget.LinearLayout.LayoutParams.WRAP_CONTENT));
        }

        // In a real implementation, this would inflate a proper list item layout
        // For scaffolding, we use a simple TextView-based approach
        android.widget.TextView tv = new android.widget.TextView(context);
        tv.setText("Recording: " + items.get(position).sessionId);
        tv.setPadding(8, 4, 8, 4);
        tv.setMaxWidth(android.widget.View.MIN_WIDTH);
        convertView.setViewChild(tv);
        convertView.setLayout(new android.widget.LinearLayout.LayoutParams(
            android.widget.LinearLayout.LayoutParams.MATCH_PARENT,
            android.widget.LinearLayout.LayoutParams.WRAP_CONTENT));

        // Set selection state
        if (items.get(position).isSelected) {
            tv.setBackgroundColor(android.graphics.Color.parseColor("#FFD700"));
        } else {
            tv.setBackgroundColor(android.graphics.Color.TRANSPARENT);
        }

        return convertView;
    }
}
