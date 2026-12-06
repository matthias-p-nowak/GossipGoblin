package com.example.hello;

import android.os.Bundle;
import android.widget.TextView;
import android.app.Activity;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_goblin);
        TextView text = findViewById(R.id.goblin_text);
        text.setText(getString(R.string.hello_text));
    }
}
