public class LamportClock {
    private int time = 0;

    public int tick() {
        return ++time;
    }

    public int receive(int receivedTime) {
        time = Math.max(time, receivedTime) + 1;
        return time;
    }

    public int getTime() {
        return time;
    }
}
