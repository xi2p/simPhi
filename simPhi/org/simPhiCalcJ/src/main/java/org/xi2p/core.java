package org.xi2p;

import java.io.PrintWriter;
import java.util.ArrayList;
import java.io.File;
import java.io.IOException;

import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine.Info;
import javax.sound.sampled.LineUnavailableException;
import javax.sound.sampled.SourceDataLine;
import javax.sound.sampled.UnsupportedAudioFileException;

public class core {
    public static final double LINE_LENGTH = 4000.0;
    public static final double WIDTH = 854.0;
    public static final double HEIGHT = 481.0;
    public static final double NOTE_WIDTH = 110.0;
    public static final double NOTE_HEIGHT = 12.0;
    public static final double NOTE_R = Math.pow(
            Math.pow(NOTE_HEIGHT/2, 2) + Math.pow(NOTE_WIDTH/2, 2), 0.5
    );
    public static final double NOTE_THETA = Math.toDegrees(
            Math.atan(NOTE_HEIGHT/NOTE_WIDTH)
    );
    public static final double BAR_WIDTH = 22;
    public static final double NOTE_X_SCALE = 220.0 / 300.0 * WIDTH / 1000.0;
    public static final double LINE_X_SCALE = 0.8 * WIDTH / 1000.0;
    public static final double LINE_Y_SCALE = -38.0 / 50.0 * HEIGHT / 700.0;
    public static final double SPEED_SCALE = 25.0;
    public static long commandNum = 0;
    public static PrintWriter printWriter;

    public static ArrayList<Judgeline> judgeline_list = new ArrayList<>();
    public static String TAP_WAVE = "";
    public static String FLICK_WAVE = "";
    public static String DRAG_WAVE = "";

    public static String respond(String command){
        commandNum++;
        String[] blocks = command.split(" ");

        switch (blocks[0]) {
            case "init":
                // command format: init TAP_WAVE DRAG_WAVE FLICK_WAVE
                TAP_WAVE = blocks[1];
                DRAG_WAVE = blocks[2];
                FLICK_WAVE = blocks[3];
                judgeline_list.clear();
                return "200 OK";
            case "cj":
                // cj -> create judgeline
                judgeline_list.add(new Judgeline());
                return "200 OK";
            case "jx":
                // jx -> judgeline x motion
                // command: jx key target origin endBeat startBeat
                judgeline_list.get(judgeline_list.size() - 1).xObject.addEvent(
                        Integer.parseInt(blocks[1]),
                        Double.parseDouble(blocks[2]),
                        Double.parseDouble(blocks[3]),
                        Double.parseDouble(blocks[4]),
                        Double.parseDouble(blocks[5])
                );
                return "200 OK";
            case "jy":
                // judgeline y motion
                // command:  jy key target origin endBeat startBeat
                judgeline_list.get(judgeline_list.size()-1).yObject.addEvent(
                        Integer.parseInt(blocks[1]),
                        Double.parseDouble(blocks[2]),
                        Double.parseDouble(blocks[3]),
                        Double.parseDouble(blocks[4]),
                        Double.parseDouble(blocks[5])
                );
                return "200 OK";
            case "ja":
                // judgeline alpha motion
                // command:  ja key target origin endBeat startBeat
                judgeline_list.get(judgeline_list.size()-1).alphaObject.addEvent(
                        Integer.parseInt(blocks[1]),
                        Double.parseDouble(blocks[2]),
                        Double.parseDouble(blocks[3]),
                        Double.parseDouble(blocks[4]),
                        Double.parseDouble(blocks[5])
                );
                return "200 OK";
            case "jd":
                // judgeline degree motion
                // command:  jd key target origin endBeat startBeat
                judgeline_list.get(judgeline_list.size()-1).angleObject.addEvent(
                        Integer.parseInt(blocks[1]),
                        Double.parseDouble(blocks[2]),
                        Double.parseDouble(blocks[3]),
                        Double.parseDouble(blocks[4]),
                        Double.parseDouble(blocks[5])
                );
                return "200 OK";
            case "jny":
                // judgeline speed motion
                // command:  js key target origin endBeat startBeat
                judgeline_list.get(judgeline_list.size()-1).noteYObject.addEvent(
                        Integer.parseInt(blocks[1]),
                        Double.parseDouble(blocks[2]),
                        Double.parseDouble(blocks[3]),
                        Double.parseDouble(blocks[4]),
                        Double.parseDouble(blocks[5])
                );
                return "200 OK";
            case "an": {
                // add note
                // command: an type x {1 if self.above else 0} alpha at end {1 if self.fake else 0} speed
                int type = Integer.parseInt(blocks[1]);
                Note note = switch (type) {
                    case 1 -> new Tap(
                            judgeline_list.get(judgeline_list.size() - 1),
                            type,
                            Double.parseDouble(blocks[2]),
                            Double.parseDouble(blocks[5]),
                            Double.parseDouble(blocks[6]),
                            "1".equals(blocks[3]),
                            Double.parseDouble(blocks[4]),
                            "1".equals(blocks[7]),
                            Double.parseDouble(blocks[8])
                    );
                    case 2 -> new Drag(
                            judgeline_list.get(judgeline_list.size() - 1),
                            type,
                            Double.parseDouble(blocks[2]),
                            Double.parseDouble(blocks[5]),
                            Double.parseDouble(blocks[6]),
                            "1".equals(blocks[3]),
                            Double.parseDouble(blocks[4]),
                            "1".equals(blocks[7]),
                            Double.parseDouble(blocks[8])
                    );
                    case 3 -> new Flick(
                            judgeline_list.get(judgeline_list.size() - 1),
                            type,
                            Double.parseDouble(blocks[2]),
                            Double.parseDouble(blocks[5]),
                            Double.parseDouble(blocks[6]),
                            "1".equals(blocks[3]),
                            Double.parseDouble(blocks[4]),
                            "1".equals(blocks[7]),
                            Double.parseDouble(blocks[8])
                    );
                    default -> new Hold(
                            judgeline_list.get(judgeline_list.size() - 1),
                            type,
                            Double.parseDouble(blocks[2]),
                            Double.parseDouble(blocks[5]),
                            Double.parseDouble(blocks[6]),
                            "1".equals(blocks[3]),
                            Double.parseDouble(blocks[4]),
                            "1".equals(blocks[7]),
                            Double.parseDouble(blocks[8])
                    );
                };
                note.id = commandNum;

                if (note.type != 4) {
                    // 非 HOLD
                    judgeline_list.get(judgeline_list.size() - 1).notHolds.add(note);
                } else {
                    judgeline_list.get(judgeline_list.size() - 1).holds.add(note);
                }

                if ("1".equals(blocks[3])) {
                    judgeline_list.get(judgeline_list.size() - 1).above1.add(note);
                } else {
                    judgeline_list.get(judgeline_list.size() - 1).above2.add(note);
                }

                return "200 OK";
            }
            case "gc":
                // get canvas
                // command format: gc beat
                double beat = Double.parseDouble(blocks[1]);
                ArrayList<Note> notes = new ArrayList<>();
                ArrayList<Note> noteBin = new ArrayList<>();
                ArrayList<Note> Eval = new ArrayList<>();
                ArrayList<Note> Audio = new ArrayList<>();

                for (Judgeline judgeline : judgeline_list){
//                    System.out.println(1);

                    judgeline.update(beat);
                    notes.addAll(judgeline.visibleNotes);

                    for (Note note : judgeline.notHolds){
                        if (note.at < beat){
                            noteBin.add(note);
                            Eval.add(note);
                            Audio.add(note);
                        }
                    }

                    for (Note note : noteBin){
                        judgeline.notHolds.remove(note);
                        if (judgeline.above1.contains(note)){
                            judgeline.above1.remove(note);
                        } else {
                            judgeline.above2.remove(note);
                        }
                    }
                    noteBin.clear();

                    for (Note note : judgeline.holds){
                        if (note.at < beat && System.currentTimeMillis() - note.lastEvalTime > 200){
                            Eval.add(note);
                            if (note.lastEvalTime == -1){
                                Audio.add(note);
                            }
                            note.lastEvalTime = System.currentTimeMillis();
                        }
                        if (note.end < beat){
                            noteBin.add(note);
                        }
                    }

                    for (Note note : noteBin){
                        judgeline.holds.remove(note);
                        if (judgeline.above1.contains(note)){
                            judgeline.above1.remove(note);
                        } else {
                            judgeline.above2.remove(note);
                        }
                    }
                    noteBin.clear();
                }
//
                for (Judgeline judgeline : judgeline_list){
                    if (judgeline.point1 != null && judgeline.point2 != null){
                        printWriter.write("%.2f %.2f %.2f %.2f %.2f|".
                                formatted(judgeline.point1[0], judgeline.point1[1],
                                        judgeline.point2[0], judgeline.point2[1],
                                        judgeline.alpha));
//                    printWriter.write("%.2f %.2f|".formatted(judgeline.x, judgeline.y));
                    }

                }
                printWriter.write("$");
                printWriter.flush();

                // 标记highlight
                ArrayList<Note> _notes = (ArrayList<Note>) notes.clone();
                for (int i=0; i < _notes.size(); i++) {
                    Note noteI = _notes.get(i);
                    for (int j=i+1; j<_notes.size(); j++){
                        Note noteJ = _notes.get(j);
                        if (noteI.at == noteJ.at){
                            noteI.highlight = true;
                            noteJ.highlight = true;
                            j--;
                            _notes.remove(noteJ);
                        }
                    }
//
                }
                for (Note note : notes){
                    printWriter.write(note.blit(beat));
                }
//                    printWriter.write("%.2f %.2f|".formatted(note.xInSurface, note.yInSurface));

                printWriter.write("$");
                printWriter.flush();

                for (Note note : Eval){
                    printWriter.write("%.2f %.2f|".formatted(note.xInSurface, note.yInSurface));
//                    printWriter.write("%.2f %.2f|".formatted(note.xInSurface, note.yInSurface));
                }

                printWriter.write("$");
                printWriter.flush();

                for (Note note : Audio){
                    switch (note.type){
                        case 1, 4 -> playWav(TAP_WAVE);
                        case 2 -> playWav(DRAG_WAVE);
                        case 3 -> playWav(FLICK_WAVE);
                    }
                    printWriter.write("%d|".formatted(note.type));
//                    printWriter.write("%.2f %.2f|".formatted(note.xInSurface, note.yInSurface));
                }

                printWriter.write("$");
                printWriter.flush();
                return "200 OK";

            case "shutdown":
                System.exit(0);
                return "200 OK";

            default:
                return "500 INVALID COMMAND HEAD";
        }

    }

    public static void playWav(String file) {
        try {
            // read wav file to audio stream
            AudioInputStream audioInputStream = AudioSystem.getAudioInputStream(new File(file));
            // read audio format from stream
            AudioFormat audioFormat = audioInputStream.getFormat();

            Info dataLineInfo = new Info(SourceDataLine.class, audioFormat);

            SourceDataLine sourceDataLine = (SourceDataLine) AudioSystem.getLine(dataLineInfo);
            byte[] b = new byte[1024];
            int len = 0;
            sourceDataLine.open(audioFormat, 1024);
            sourceDataLine.start();
            while ((len = audioInputStream.read(b)) > 0) {
                sourceDataLine.write(b, 0, len);
            }

            audioInputStream.close();
            sourceDataLine.drain();
            sourceDataLine.close();

        } catch (UnsupportedAudioFileException | IOException | LineUnavailableException e) {
            e.printStackTrace();
        }

    }
}
