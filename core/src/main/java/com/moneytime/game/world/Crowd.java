package com.moneytime.game.world;

import com.badlogic.gdx.graphics.g3d.Model;
import com.badlogic.gdx.graphics.g3d.ModelInstance;
import com.badlogic.gdx.math.Matrix4;
import com.badlogic.gdx.math.Vector3;
import com.badlogic.gdx.utils.Array;
import com.moneytime.game.Assets;

/** Bleachers with bobbing fan billboards in three zones. */
public final class Crowd {
    private static class Fan {
        ModelInstance inst;
        Matrix4 base = new Matrix4();
        float phase;
        float speed;
    }

    private final Array<Fan> fans = new Array<Fan>();
    private float excite = 0.2f;
    private float t = 0f;

    public Crowd(Assets assets, Array<ModelInstance> lit, Array<ModelInstance> unlit, Array<Model> models) {
        // bleacher steps (one model, instanced per zone)
        Model bleacher = buildBleacher(assets);
        models.add(bleacher);
        float[][] zones = {
            {-14.6f, 8f, 90f},   // left sideline, faces +x
            {14.6f, 8f, -90f},   // right sideline, faces -x
            {0f, -10.6f, 0f},    // behind hoop, faces +z
        };
        int variant = 0;
        for (float[] z : zones) {
            ModelInstance bleacherInst = new ModelInstance(bleacher);
            bleacherInst.transform.translate(z[0], 0, z[1]);
            if (z[2] != 0) {
                bleacherInst.transform.rotate(Vector3.Y, z[2]);
            }
            lit.add(bleacherInst);
            // fans: 5 rows x 4 panels per zone
            for (int row = 0; row < 5; row++) {
                float up = 0.75f * (row + 1) + 0.45f;
                float back = -row * 0.85f + 0.32f;
                for (int i = 0; i < 4; i++) {
                    Fan f = new Fan();
                    Model crowdModel = assets.obj("models/crowd_plane.obj");
                    crowdModel.materials.get(0).set(com.badlogic.gdx.graphics.g3d.attributes.TextureAttribute
                        .createDiffuse(assets.tex("textures/crowd_" + (variant % 4))));
                    models.add(crowdModel);
                    f.inst = new ModelInstance(crowdModel);
                    f.base.setToTranslation(z[0], 0, z[1]);
                    if (z[2] != 0) {
                        f.base.rotate(Vector3.Y, z[2]);
                    }
                    f.base.translate(-6.3f + i * 4.2f, up, back);
                    f.inst.transform.set(f.base);
                    f.phase = (float) Math.random() * 6.28f;
                    f.speed = 2.2f + (float) Math.random() * 1.6f;
                    unlit.add(f.inst);
                    fans.add(f);
                    variant++;
                }
            }
        }
    }

    private Model buildBleacher(Assets assets) {
        com.badlogic.gdx.graphics.g3d.utils.ModelBuilder mb = new com.badlogic.gdx.graphics.g3d.utils.ModelBuilder();
        com.badlogic.gdx.graphics.g3d.Material mat = new com.badlogic.gdx.graphics.g3d.Material(
            com.badlogic.gdx.graphics.g3d.attributes.ColorAttribute.createDiffuse(
                new com.badlogic.gdx.graphics.Color(0.3f, 0.32f, 0.37f, 1)));
        mb.begin();
        for (int k = 0; k < 5; k++) {
            mb.node().id = "step" + k;
            mb.part("step" + k, com.badlogic.gdx.graphics.GL20.GL_TRIANGLES,
                com.badlogic.gdx.graphics.VertexAttributes.Usage.Position
                    | com.badlogic.gdx.graphics.VertexAttributes.Usage.Normal, mat)
                .box(0, 0.375f * (k + 1), -k * 0.85f, 26f, 0.75f * (k + 1), 0.85f);
        }
        return mb.end();
    }

    public void excite(float amt) {
        excite = Math.min(1f, Math.max(excite, amt));
    }

    public void update(float dt) {
        t += dt;
        excite = Math.max(0.15f, excite - dt * 0.25f);
        for (Fan f : fans) {
            float bob = (float) Math.sin(t * f.speed + f.phase) * (0.012f + 0.05f * excite);
            f.inst.transform.set(f.base).translate(0, bob, 0);
        }
    }
}
