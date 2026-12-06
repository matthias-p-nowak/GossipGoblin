package com.example.goblin.service;

import android.app.Notification;
import android.app.NotificationChannel;
import android.content.Context;
import android.os.Build;
import android.util.Log;

/**
 * Creates and manages the notification for the Gossip Goblin app.
 * Displays play/pause state, recording time, and a beep on toggle.
 */
public class NotificationHelper {
    private static final String TAG = "NotificationHelper";
    private static final String CHANNEL_ID = "goblin_notifications";

    /**
     * Creates the notification channel (Android O+).
     */
    public static void createChannel(Context context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(
                CHANNEL_ID,
                "Gossip Goblin",
                NotificationManager.IMPORTANCE_LOW
            );
            channel.setDescription("Gossip Goblin - audio monitoring and recording notifications");
            context.getNotificationManager().createNotificationChannel(channel);
        }
    }

    /**
     * Shows a notification for the playback panel.
     */
    public static void showPlaybackNotification(Context context, boolean isPlaying) {
        String title = isPlaying ? "Gossip Goblin - Recording" : "Gossip Goblin - Playing";
        String text = isPlaying
            ? "Recording in progress"
            : "Recording paused"; // Will be updated to show exact time

        Notification notification = new Notification.Builder(context)
            .setContentTitle(title)
            .setContentText(text)
            .setSmallIcon(android.R.drawable.ic_media_play)
            .setPriority(NotificationManager.PRIORITY_DEFAULT)
            .build();

        context.startForegroundNotification(notification);
    }
}
