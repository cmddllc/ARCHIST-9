using System.Diagnostics;
using System.Windows;
using System.Windows.Media.Animation;
using System.Windows.Threading;

namespace Archist.Shell;

public partial class MainWindow : Window
{
    private readonly DispatcherTimer _clock = new() { Interval = TimeSpan.FromSeconds(1) };

    public MainWindow()
    {
        InitializeComponent();
        Loaded += (_, _) =>
        {
            _clock.Tick += (_, _) => ClockText.Text = DateTime.Now.ToString("ddd, MMM d   h:mm tt");
            _clock.Start();
            ClockText.Text = DateTime.Now.ToString("ddd, MMM d   h:mm tt");
            BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(260)));
        };
        MouseDown += (_, e) =>
        {
            if (e.LeftButton == System.Windows.Input.MouseButtonState.Pressed &&
                e.ChangedButton == System.Windows.Input.MouseButton.Left)
            {
                try { DragMove(); } catch (InvalidOperationException) { }
            }
        };
    }

    private static void Launch(string file, string? args = null)
    {
        try { Process.Start(new ProcessStartInfo(file, args ?? "") { UseShellExecute = true }); }
        catch (Exception ex) { MessageBox.Show($"Could not start {file}.\n{ex.Message}", "ARCHIST", MessageBoxButton.OK, MessageBoxImage.Warning); }
    }

    private void Start_Click(object sender, RoutedEventArgs e) =>
        StartPanel.Visibility = StartPanel.Visibility == Visibility.Visible ? Visibility.Collapsed : Visibility.Visible;
    private void Files_Click(object sender, RoutedEventArgs e) => Launch("explorer.exe");
    private void Notepad_Click(object sender, RoutedEventArgs e) => Launch("notepad.exe");
    private void Terminal_Click(object sender, RoutedEventArgs e) => Launch("cmd.exe");
    private void Audio_Click(object sender, RoutedEventArgs e) => MessageBox.Show("ARCHIST Audio Player is planned for the next shell milestone.", "ARCHIST");
    private void Settings_Click(object sender, RoutedEventArgs e) => Launch("ms-settings:");
}
