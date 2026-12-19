package com.moneytime.game;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.audio.Music;
import com.badlogic.gdx.audio.Sound;
import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.graphics.GL20;
import com.badlogic.gdx.graphics.Pixmap;
import com.badlogic.gdx.graphics.Texture;
import com.badlogic.gdx.graphics.g2d.BitmapFont;
import com.badlogic.gdx.graphics.g2d.TextureRegion;
import com.badlogic.gdx.graphics.g3d.Material;
import com.badlogic.gdx.graphics.g3d.Model;
import com.badlogic.gdx.graphics.g3d.attributes.ColorAttribute;
import com.badlogic.gdx.graphics.g3d.attributes.FloatAttribute;
import com.badlogic.gdx.graphics.g3d.attributes.TextureAttribute;
import com.badlogic.gdx.graphics.g3d.loader.ObjLoader;
import com.badlogic.gdx.graphics.VertexAttributes;
import com.badlogic.gdx.graphics.g3d.utils.MeshPartBuilder;
import com.badlogic.gdx.graphics.g3d.utils.ModelBuilder;
import com.badlogic.gdx.scenes.scene2d.utils.TextureRegionDrawable;
import com.badlogic.gdx.utils.Disposable;

import java.util.HashMap;
import java.util.Map;

/** Central asset store: textures, fonts, sounds, 3D models, UI drawables. */
public final class Assets implements Disposable {
    private final Map<String, Texture> textures = new HashMap<String, Texture>();
    private final Map<String, BitmapFont> fonts = new HashMap<String, BitmapFont>();
    private final Map<String, Sound> sounds = new HashMap<String, Sound>();
    private final Map<String, Texture> drawables = new HashMap<String, Texture>();
    private final ObjLoader objLoader = new ObjLoader();

    // shared 3D models
    public Model skydome, floorCourt, ground, rim, net, trophy, rackModel, standModel;
    public Model boardPlane, crowdPlane, fencePlane, skylinePlane, shadowPlane;
    public Model ballClassic, ballMoney, ballNeon;

    private static final String[] TEX_PATHS = {
        "textures/court", "textures/concrete", "textures/board", "textures/fence",
        "textures/sky_dusk", "textures/sky_day", "textures/sky_night",
        "textures/skyline_dusk", "textures/skyline_day", "textures/skyline_night",
        "textures/crowd_0", "textures/crowd_1", "textures/crowd_2", "textures/crowd_3",
        "textures/ball_classic", "textures/ball_money", "textures/ball_neon",
        "textures/glow", "textures/blob",
        "ui/title", "ui/icon_rack", "ui/icon_deep", "ui/icon_coin", "ui/icon_lock",
        "ui/icon_star", "ui/icon_star_dim", "ui/icon_fire", "ui/icon_trophy", "ui/icon_ball",
    };

    public Assets() {
        for (String p : TEX_PATHS) {
            Texture t = new Texture(Gdx.files.internal(p + ".png"));
            t.setFilter(Texture.TextureFilter.Linear, Texture.TextureFilter.Linear);
            if (p.equals("textures/court") || p.equals("textures/concrete") || p.equals("textures/fence")) {
                t.setWrap(Texture.TextureWrap.Repeat, Texture.TextureWrap.Repeat);
            }
            textures.put(p, t);
        }
        fonts.put("small", new BitmapFont(Gdx.files.internal("fonts/font_small.fnt")));
        fonts.put("med", new BitmapFont(Gdx.files.internal("fonts/font_med.fnt")));
        fonts.put("big", new BitmapFont(Gdx.files.internal("fonts/font_big.fnt")));
        String[] snd = {"bounce", "bounce2", "rim", "swish", "net", "whistle", "buzzer",
            "coin", "cheer", "aww", "click", "ding"};
        for (String s : snd) {
            sounds.put(s, Gdx.audio.newSound(Gdx.files.internal("sounds/" + s + ".wav")));
        }
        buildUiDrawables();

        skydome = obj("models/skydome.obj", new Color(1, 1, 1, 1), "textures/sky_dusk");
        floorCourt = obj("models/floor_court.obj", Color.WHITE, "textures/court");
        ground = obj("models/ground.obj", Color.WHITE, "textures/concrete");
        rim = obj("models/rim.obj", new Color(0.92f, 0.42f, 0.14f, 1), null);
        setSpecular(rim, 0.35f);
        net = obj("models/net.obj", new Color(0.94f, 0.94f, 0.96f, 1), null);
        trophy = obj("models/trophy.obj", new Color(0.94f, 0.76f, 0.28f, 1), null);
        setSpecular(trophy, 0.6f);
        ballClassic = obj("models/ball.obj", Color.WHITE, "textures/ball_classic");
        ballMoney = obj("models/ball.obj", Color.WHITE, "textures/ball_money");
        ballNeon = obj("models/ball.obj", Color.WHITE, "textures/ball_neon");
        rackModel = buildRack();
        standModel = buildStand();
        boardPlane = obj("models/board_plane.obj", Color.WHITE, "textures/board");
        crowdPlane = obj("models/crowd_plane.obj", Color.WHITE, null);
        fencePlane = obj("models/fence_plane.obj", Color.WHITE, "textures/fence");
        skylinePlane = obj("models/skyline_plane.obj", Color.WHITE, null);
        shadowPlane = obj("models/shadow_plane.obj", Color.WHITE, "textures/blob");
    }

    private void buildUiDrawables() {
        drawables.put("white", solid(4, 4, Color.WHITE));
        drawables.put("panel", rounded(64, 64, new Color(0.07f, 0.09f, 0.12f, 0.82f), 12));
        drawables.put("panel2", rounded(64, 64, new Color(0.13f, 0.16f, 0.21f, 0.95f), 12));
        drawables.put("btn", rounded(64, 64, UiTheme.ACCENT, 12));
        drawables.put("btnDown", rounded(64, 64, UiTheme.ACCENT_DARK, 12));
        drawables.put("btnGreen", rounded(64, 64, UiTheme.GREEN, 12));
        drawables.put("btnGold", rounded(64, 64, UiTheme.GOLD, 12));
        drawables.put("btnGray", rounded(64, 64, new Color(0.32f, 0.35f, 0.4f, 1), 12));
    }

    private Texture solid(int w, int h, Color c) {
        Pixmap pm = new Pixmap(w, h, Pixmap.Format.RGBA8888);
        pm.setColor(c);
        pm.fill();
        Texture t = new Texture(pm);
        pm.dispose();
        return t;
    }

    private Texture rounded(int w, int h, Color c, int r) {
        Pixmap pm = new Pixmap(w, h, Pixmap.Format.RGBA8888);
        pm.setColor(c);
        pm.fillRectangle(0, r, w, h - 2 * r);
        pm.fillRectangle(r, 0, w - 2 * r, h);
        pm.fillCircle(r, r, r);
        pm.fillCircle(w - r, r, r);
        pm.fillCircle(r, h - r, r);
        pm.fillCircle(w - r, h - r, r);
        Texture t = new Texture(pm);
        pm.dispose();
        return t;
    }

    /** Loads an OBJ with a fresh Model + material (diffuse color or texture). */
    public Model obj(String path, Color color, String texKey) {
        Model m = objLoader.loadModel(Gdx.files.internal(path), false);
        Material mat = m.materials.get(0);
        if (texKey != null) {
            mat.set(TextureAttribute.createDiffuse(tex(texKey)));
            mat.set(FloatAttribute.createShininess(0.15f));
        } else {
            mat.set(ColorAttribute.createDiffuse(color));
            mat.set(ColorAttribute.createSpecular(new Color(0.25f, 0.25f, 0.25f, 1)));
            mat.set(FloatAttribute.createShininess(0.1f));
        }
        return m;
    }

    /** Loads an OBJ and returns the model with default gray material (caller sets materials). */
    public Model obj(String path) {
        return objLoader.loadModel(Gdx.files.internal(path), false);
    }

    public void setSpecular(Model m, float shininess) {
        for (Material mat : m.materials) {
            mat.set(ColorAttribute.createSpecular(new Color(0.4f, 0.4f, 0.4f, 1)));
            mat.set(FloatAttribute.createShininess(shininess));
        }
    }

    private Model buildRack() {
        ModelBuilder mb = new ModelBuilder();
        Material gray = new Material(ColorAttribute.createDiffuse(new Color(0.55f, 0.57f, 0.62f, 1)));
        Material red = new Material(ColorAttribute.createDiffuse(new Color(0.75f, 0.2f, 0.16f, 1)));
        mb.begin();
        mb.node().id = "base";
        mb.part("base", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal,
            gray).box(0, 0.03f, 0, 0.62f, 0.06f, 0.36f);
        mb.node().id = "back";
        mb.part("back", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal,
            red).box(0, 0.24f, 0.11f, 0.62f, 0.42f, 0.04f);
        mb.node().id = "wheelL";
        mb.part("wheelL", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal,
            gray).box(-0.26f, 0.07f, 0, 0.08f, 0.14f, 0.08f);
        mb.node().id = "wheelR";
        mb.part("wheelR", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal,
            gray).box(0.26f, 0.07f, 0, 0.08f, 0.14f, 0.08f);
        return mb.end();
    }

    private Model buildStand() {
        ModelBuilder mb = new ModelBuilder();
        Material gray = new Material(ColorAttribute.createDiffuse(new Color(0.5f, 0.53f, 0.58f, 1)));
        mb.begin();
        mb.node().id = "pole";
        mb.part("pole", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal,
            gray).box(0, 1.1f, 0, 0.06f, 2.2f, 0.06f);
        mb.node().id = "arm";
        mb.part("arm", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal,
            gray).box(0, 2.18f, 0, 0.34f, 0.05f, 0.34f);
        return mb.end();
    }

    public Texture tex(String key) {
        return textures.get(key);
    }

    public BitmapFont font(String key) {
        return fonts.get(key);
    }

    public Sound sound(String key) {
        return sounds.get(key);
    }

    public Texture drawable(String key) {
        return drawables.get(key);
    }

    public TextureRegionDrawable region(String key) {
        return new TextureRegionDrawable(new TextureRegion(drawable(key)));
    }

    public Texture jerseyTex(String id) {
        return textures.get("textures/jersey_" + id);
    }

    public Texture shoesTex(String id) {
        return textures.get("textures/shoes_" + id);
    }

    public Texture ballTexOf(String ballItem) {
        if ("bt_money".equals(ballItem)) {
            return tex("textures/ball_money");
        }
        if ("bt_neon".equals(ballItem)) {
            return tex("textures/ball_neon");
        }
        return tex("textures/ball_classic");
    }

    public Model ballModelOf(String ballItem) {
        if ("bt_money".equals(ballItem)) {
            return ballMoney;
        }
        if ("bt_neon".equals(ballItem)) {
            return ballNeon;
        }
        return ballClassic;
    }

    @Override
    public void dispose() {
        for (Texture t : textures.values()) {
            t.dispose();
        }
        for (Texture t : drawables.values()) {
            t.dispose();
        }
        for (BitmapFont f : fonts.values()) {
            f.dispose();
        }
        for (Sound s : sounds.values()) {
            s.dispose();
        }
        if (music != null) {
            music.dispose();
        }
    }

    private Music music;

    public Music music() {
        if (music == null) {
            music = Gdx.audio.newMusic(Gdx.files.internal("sounds/music.wav"));
            music.setLooping(true);
            music.setVolume(0.5f);
        }
        return music;
    }
}
