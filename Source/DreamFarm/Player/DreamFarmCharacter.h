// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DreamFarmCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UCharacterMovementComponent;
class UInputAction;
class UInputComponent;
class UFarmPlacementComponent;
class UFarmToolComponent;
struct FInputActionValue;

/** Locomotion states for the DreamFarm player character */
UENUM(BlueprintType)
enum class EDreamFarmLocomotionState : uint8
{
	Walking UMETA(DisplayName = "Walking"),
	Sprinting UMETA(DisplayName = "Sprinting")
};

/**
 * Third-person player character for DreamFarm.
 * Handles cozy movement (walk/sprint/jump), camera boom collision & zoom,
 * and Enhanced Input routing.
 */
UCLASS(abstract)
class ADreamFarmCharacter : public ACharacter
{
	GENERATED_BODY()

	/** Camera boom positioning the camera behind the character */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<USpringArmComponent> CameraBoom;

	/** Follow camera */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UCameraComponent> FollowCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UFarmPlacementComponent> FarmPlacement;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UFarmToolComponent> FarmTools;

protected:
	/** Jump Input Action */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> JumpAction;

	/** Move Input Action */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> MoveAction;

	/** Look Input Action (Gamepad) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> LookAction;

	/** Mouse Look Input Action */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> MouseLookAction;

	/** Sprint Input Action (Hold Shift) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> SprintAction;

	/** Camera Zoom Input Action (Mouse Wheel Axis) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> CameraZoomAction;

	/** Normal walking speed in cm/s */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Movement", meta = (ClampMin = "50.0", ClampMax = "2000.0", Units = "cm/s"))
	float WalkSpeed = 450.0f;

	/** Sprinting speed in cm/s */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Movement", meta = (ClampMin = "100.0", ClampMax = "2500.0", Units = "cm/s"))
	float SprintSpeed = 700.0f;

	/** Default camera boom distance from character */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera|Zoom", meta = (ClampMin = "100.0", ClampMax = "1200.0", Units = "cm"))
	float DefaultCameraArmLength = 380.0f;

	/** Minimum camera zoom distance */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera|Zoom", meta = (ClampMin = "100.0", ClampMax = "1000.0", Units = "cm"))
	float MinCameraArmLength = 220.0f;

	/** Maximum camera zoom distance */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera|Zoom", meta = (ClampMin = "200.0", ClampMax = "1500.0", Units = "cm"))
	float MaxCameraArmLength = 650.0f;

	/** Distance added/subtracted per zoom input step */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera|Zoom", meta = (ClampMin = "5.0", ClampMax = "200.0", Units = "cm"))
	float CameraZoomStep = 40.0f;

	/** Interpolation speed when zooming the camera */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera|Zoom", meta = (ClampMin = "1.0", ClampMax = "30.0"))
	float CameraZoomInterpSpeed = 10.0f;

	/** Socket offset for the camera boom so the character sits slightly below screen center */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera")
	FVector CameraSocketOffset = FVector(0.0f, 0.0f, 55.0f);

private:
	/** Cached movement component to avoid repeated lookups */
	UPROPERTY(Transient)
	TObjectPtr<UCharacterMovementComponent> CachedMovementComponent;

	/** Current locomotion state */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Movement", meta = (AllowPrivateAccess = "true"))
	EDreamFarmLocomotionState LocomotionState = EDreamFarmLocomotionState::Walking;

	/** Target arm length for smooth zoom interpolation (Tick enabled only while interpolating) */
	float DesiredCameraArmLength = 380.0f;

	/** Tracks the InputComponent already bound to prevent duplicate action bindings */
	TWeakObjectPtr<UInputComponent> BoundInputComponent;

public:
	/** Constructor */
	ADreamFarmCharacter();

	virtual void PostInitializeComponents() override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

protected:
	/** Initialize input action bindings */
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

	/** Called for movement input */
	void Move(const FInputActionValue& Value);

	/** Called for looking input */
	void Look(const FInputActionValue& Value);

	/** Called when sprint starts */
	void HandleSprintStarted();

	/** Called when sprint ends */
	void HandleSprintCompleted();

	/** Called for camera zoom input */
	void HandleCameraZoom(const FInputActionValue& Value);

	/** Transitions locomotion state and updates movement speed only when changed */
	void SetLocomotionState(EDreamFarmLocomotionState NewState);

public:
	/** Handles move inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoMove(float Right, float Forward);

	/** Handles look inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoLook(float Yaw, float Pitch);

	/** Handles jump pressed inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoJumpStart();

	/** Handles jump released inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoJumpEnd();

	/** Handles zoom step (-1/1 or scroll axis value) */
	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoCameraZoom(float ZoomAxis);

	/** Resets temporary movement states (such as sprinting) when entering UI mode */
	UFUNCTION(BlueprintCallable, Category = "Movement")
	void ResetMovementState();

	/** Returns current locomotion state */
	UFUNCTION(BlueprintPure, Category = "Movement")
	EDreamFarmLocomotionState GetLocomotionState() const { return LocomotionState; }

	/** Returns CameraBoom subobject */
	FORCEINLINE USpringArmComponent* GetCameraBoom() const { return CameraBoom; }

	/** Returns FollowCamera subobject */
	FORCEINLINE UCameraComponent* GetFollowCamera() const { return FollowCamera; }
};
