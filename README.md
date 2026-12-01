package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorSimple;

@TeleOp(name = "Mecanum + Intake + Shooter")
public class MecanumIntakeAndShooter extends LinearOpMode {

    @Override
    public void runOpMode() {
        // 1. Drive Motors
        DcMotor frontLeft = hardwareMap.dcMotor.get("front_left");
        DcMotor backLeft = hardwareMap.dcMotor.get("back_left");
        DcMotor frontRight = hardwareMap.dcMotor.get("front_right");
        DcMotor backRight = hardwareMap.dcMotor.get("back_right");

        // 2. Intake & Shooter Motors
        DcMotor intake = hardwareMap.dcMotor.get("intake");
        DcMotor shooter = hardwareMap.dcMotor.get("shooter");

        // 3. Motor Directions (Flip FORWARD to REVERSE if a motor spins backward)
        frontLeft.setDirection(DcMotorSimple.Direction.REVERSE);
        backLeft.setDirection(DcMotorSimple.Direction.REVERSE);
        intake.setDirection(DcMotorSimple.Direction.FORWARD);
        shooter.setDirection(DcMotorSimple.Direction.FORWARD);

        // 4. Zero Power Behavior
        frontLeft.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);
        backLeft.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);
        frontRight.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);
        backRight.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);
        
        intake.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.COAST);
        shooter.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.COAST);

        shooter.setMode(DcMotor.RunMode.RUN_WITHOUT_ENCODER);

        // Toggle state variables
        boolean intakeOn = false;
        boolean lastButtonX = false;

        boolean shooterOn = false;
        boolean lastButtonA = false;

        telemetry.addData("Status", "Initialized - Ready");
        telemetry.update();

        waitForStart();

        while (opModeIsActive()) {
            // --- MECANUM DRIVE ---
            double y = -gamepad1.left_stick_y;
            double x = gamepad1.left_stick_x * 1.1;
            double rx = gamepad1.right_stick_x;

            double denominator = Math.max(Math.abs(y) + Math.abs(x) + Math.abs(rx), 1.0);
            frontLeft.setPower((y + x + rx) / denominator);
            backLeft.setPower((y - x + rx) / denominator);
            frontRight.setPower((y - x - rx) / denominator);
            backRight.setPower((y + x - rx) / denominator);

            // --- INTAKE TOGGLE (Button X) ---
            boolean currentButtonX = gamepad1.x;
            if (currentButtonX && !lastButtonX) {
                intakeOn = !intakeOn;
            }
            lastButtonX = currentButtonX;

            // --- SHOOTER TOGGLE (Button A) ---
            boolean currentButtonA = gamepad1.a;
            if (currentButtonA && !lastButtonA) {
                shooterOn = !shooterOn;
            }
            lastButtonA = currentButtonA;

            // --- APPLY POWERS ---
            if (gamepad1.b) {
                // Hold B to reverse both motors and clear jams
                intakeOn = false;
                shooterOn = false;
                intake.setPower(-1.0);
                shooter.setPower(-1.0);
            } else {
                intake.setPower(intakeOn ? 1.0 : 0.0);
                shooter.setPower(shooterOn ? 1.0 : 0.0);
            }

            // --- TELEMETRY ---
            telemetry.addData("Intake (X)", intakeOn ? "ON" : "OFF");
            telemetry.addData("Shooter (A)", shooterOn ? "ON" : "OFF");
            telemetry.update();
        }
    }
}
