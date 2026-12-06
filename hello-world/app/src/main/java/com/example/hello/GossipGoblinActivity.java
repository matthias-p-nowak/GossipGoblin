package com.example.hello;

import android.os.Bundle;
import android.app.Activity;
import android.widget.TextView;

public class GossipGoblinActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_goblin);
        TextView text = findViewById(R.id.goblin_text);
        text.setText(getString(R.string.goblin_welcome));
    }
}
