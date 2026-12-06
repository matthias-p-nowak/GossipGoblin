package com.example.goblin.service;

import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.util.Log;

/**
 * Handles sharing of recordings via Android's share sheet.
 * Supports single selection (playback) and multi-selection (sharing).
 */
public class SharingHelper {
    private static final String TAG = "SharingHelper";

    /**
     * Shares the selected recordings using the Android share sheet.
     * @param context The application context
     * @param selectedItems The list of recording items to share
     */
    public void shareRecordings(Context context, List<RecordingListAdapter.RecordingItem> selectedItems) {
        if (selectedItems == null || selectedItems.isEmpty()) {
            Log.w(TAG, "No recordings to share");
            return;
        }

        // Build a content URI for the recordings
        StringBuilder uriBuilder = new StringBuilder();
        uriBuilder.append("content://media/external/audio/recordings/");
        for (int i = 0; i < selectedItems.size(); i++) {
            if (i > 0) uriBuilder.append(";");
            String sessionId = selectedItems.get(i).sessionId;
            uriBuilder.append(sessionId);
        }

        Intent shareIntent = new Intent(Intent.ACTION_SEND);
        shareIntent.setType("audio/*");
        shareIntent.putExtra(Intent.EXTRA_STREAM, uriBuilder.toString());
        shareIntent.putExtra(Intent.EXTRA_TEXT, "Gossip Goblin recording: " + selectedItems.size() + " session(s)");

        // Check if there's a share target
        ContextCompat.checkSelfPermission(context, android.Manifest.permission.READ_MEDIA_AUDIO);
        Intent chooser = new Intent();
        chooser.setAction(Intent.ACTION_SEND);
        chooser.setType("audio/*");
        chooser.putExtra(Intent.EXTRA_STREAM, uriBuilder.toString());
        chooser.putExtra(Intent.EXTRA_TEXT, "Gossip Goblin recording: " + selectedItems.size() + " session(s)");

        context.startActivity(Intent.create(chooser));
        Log.d(TAG, "Sharing intent created for " + selectedItems.size() + " recordings");
    }
}
