package com.customhitsounds.gui;

import com.customhitsounds.render.Painter;

/** Pixel icons. '#' is the main color, 'o' a lighter and '+' a darker shade of it. */
public enum Icon {
	CRIT(
		"....#....",
		".#..#..#.",
		"..#.o.#..",
		"...ooo...",
		"##ooooo##",
		"...ooo...",
		"..#.o.#..",
		".#..#..#.",
		"....#...."),
	STRONG(
		"......ooo",
		".....oo##",
		"....oo##.",
		"...oo##..",
		"#.oo##...",
		"##o##....",
		".###.....",
		"#+.##....",
		"+........"),
	SPRINT(
		"...###...",
		"...o##...",
		"...o##...",
		"...o##...",
		"...o###..",
		"#..o####.",
		"...o#####",
		"#.o######",
		"..+++++++"),
	SWEEP(
		"..oooo...",
		".oo####..",
		"oo..####.",
		"......##+",
		".......##",
		".......#+",
		"......##.",
		".....##..",
		"...++...."),
	WEAK(
		"......###",
		".....#..#",
		"....#..#.",
		"...#..#..",
		"#.#..#...",
		"##..#....",
		".###.....",
		"#..##....",
		"........."),
	NO_DAMAGE(
		"####o####",
		"#oo#####+",
		"#o#####++",
		"#o#####++",
		"#######++",
		".#####++.",
		".####++..",
		"..##++...",
		"....+...."),
	HURT(
		".##...##.",
		"#oo#.####",
		"#o#######",
		"########+",
		"########+",
		".######+.",
		"..####+..",
		"...##+...",
		"....+...."),
	SMALL_FALL(
		".........",
		"....#....",
		"....#....",
		"....#....",
		"..#####..",
		"...###...",
		"....#....",
		".........",
		"ooooooooo"),
	BIG_FALL(
		"...###...",
		"...###...",
		"...###...",
		"#########",
		".#######.",
		"..#####..",
		"o..###..o",
		".o..#..o.",
		"oo+ooo+oo"),
	PLAY(
		"#......",
		"###....",
		"#####..",
		"#######",
		"#####..",
		"###....",
		"#......"),
	STOP(
		"#####",
		"#####",
		"#####",
		"#####",
		"#####"),
	PLUS(
		"..#..",
		"..#..",
		"#####",
		"..#..",
		"..#.."),
	CHECK(
		".......#",
		"......##",
		"#....##.",
		"##..##..",
		".####...",
		"..##...."),
	SEARCH(
		".####....",
		"#....#...",
		"#....#...",
		"#....#...",
		"#....#...",
		".####....",
		"....##...",
		".....##..",
		"......##."),
	GEAR(
		"...##...",
		".#.##.#.",
		"..####..",
		"###..###",
		"###..###",
		"..####..",
		".#.##.#.",
		"...##..."),
	FOLDER(
		".........",
		"####.....",
		"#...####.",
		"#.......#",
		"#oooooooo",
		"#o######+",
		"#o######+",
		"########+",
		"........."),
	CLOSE(
		"#.....#",
		"##...##",
		".##.##.",
		"..###..",
		".##.##.",
		"##...##",
		"#.....#"),
	RESET(
		"..#......",
		".##......",
		"#######..",
		".##....#.",
		"..#.....#",
		"........#",
		".......#.",
		"...####.."),
	BOTH(
		"..###....",
		"..#.##...",
		"..#..#...",
		"..#...o..",
		"..#...o..",
		"###.ooooo",
		"###...o..",
		"###...o..",
		"........."),
	DOWN(
		"#####",
		".###.",
		"..#..");

	private final String[] rows;

	Icon(String... rows) {
		this.rows = rows;
	}

	public int width() {
		return rows[0].length();
	}

	public int height() {
		return rows.length;
	}

	public void draw(Painter p, int x, int y, int color) {
		draw(p, x, y, color, shade(color, 1.35f), shade(color, 0.6f));
	}

	public void draw(Painter p, int x, int y, int color, int light, int dark) {
		for (int r = 0; r < rows.length; r++) {
			String row = rows[r];
			int c = 0;
			while (c < row.length()) {
				char ch = row.charAt(c);
				int start = c;
				while (c < row.length() && row.charAt(c) == ch) c++;
				if (ch == '.') continue;
				p.fill(x + start, y + r, x + c, y + r + 1, ch == 'o' ? light : ch == '+' ? dark : color);
			}
		}
	}

	/** Centered in a box. */
	public void center(Painter p, int x, int y, int w, int h, int color) {
		draw(p, x + (w - width()) / 2, y + (h - height()) / 2, color);
	}

	static int shade(int argb, float f) {
		int r = Math.min(255, Math.round(((argb >> 16) & 0xFF) * f));
		int g = Math.min(255, Math.round(((argb >> 8) & 0xFF) * f));
		int b = Math.min(255, Math.round((argb & 0xFF) * f));
		return (argb & 0xFF000000) | r << 16 | g << 8 | b;
	}
}
