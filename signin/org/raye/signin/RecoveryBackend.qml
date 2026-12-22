// The security-question service of raye-settings, when it is installed.
// Only RecoveryService loads this file, through a Loader: on a system
// without org.raye.signin.recovery the import fails, the Loader reports
// an error, and the screens simply show no "I forgot" link.
import org.raye.signin.recovery

SignInRecovery {}
