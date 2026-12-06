package com.example.goblin.ui;

import android.content.Context;
import android.content.Intent;
import android.view.View;
import android.widget.BaseAdapter;
import android.widget.ListView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.List;

/**
 * Custom list view for the recordings list.
 * Supports single selection (playback) and multi-selection (sharing).
 */
public class RecordingListView extends ListView {
    private RecordingListAdapter adapter;
    private List<RecordingListAdapter.RecordingItem> selectedItems = new ArrayList<>();

    public RecordingListView(Context context) {
        super(context);
    }

    public RecordingListView(Context context, int layoutResourceId) {
        super(context, layoutResourceId);
    }

    @Override
    protected void onInitializeView() {
        super.onInitializeView();
        adapter = new RecordingListAdapter(getContext(), new ArrayList<>());
        setAdapter(adapter);
    }

    /**
     * Sets the list of recordings to display.
     */
    public void setRecordings(List<RecordingListAdapter.RecordingItem> recordings) {
        adapter = new RecordingListAdapter(getContext(), recordings);
        this.setAdapter(adapter);
    }

    /**
     * Toggles selection for the item at the given position.
     */
    public void toggleSelection(int position) {
        if (selectedItems.contains(adapter.getItem(position))) {
            selectedItems.remove(adapter.getItem(position));
        } else {
            selectedItems.add(adapter.getItem(position));
        }
        adapter.setSelected(position, !adapter.isSelected(position));
    }

    /**
     * Returns the list of currently selected items.
     */
    public List<RecordingListAdapter.RecordingItem> getSelectedItems() {
        return new ArrayList<>(selectedItems);
    }

    /**
     * Clears all selections.
     */
    public void clearSelection() {
        selectedItems.clear();
        adapter.clear();
    }
}
