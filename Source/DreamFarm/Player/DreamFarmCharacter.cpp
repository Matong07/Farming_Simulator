// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#include "Player/DreamFarmCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "DreamFarm.h"
#include "Farming/FarmPlacementComponent.h"
#include "Farming/FarmToolComponent.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"

ADreamFarmCharacter::ADreamFarmCharacter()
{
	FarmPlacement = CreateDefaultSubobject<UFarmPlacementComponent>(TEXT("FarmPlacement"));
	FarmTools = CreateDefaultSubobject<UFarmToolComponent>(TEXT("FarmTools"));
	// Tick is enabled on demand only while camera zoom is interpolating.
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	// Set size for collision capsule
	GetCapsuleComponent()->InitCapsuleSize(42.0f, 96.0f);

	// Don't rotate when the controller rotates. Let that just affect the camera.
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	// Configure character movement
	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	MoveComp->bOrientRotationToMovement = true;
	MoveComp->RotationRate = FRotator(0.0f, 540.0f, 0.0f);
	MoveComp->JumpZVelocity = 480.0f;
	MoveComp->AirControl = 0.35f;
	MoveComp->MaxWalkSpeed = WalkSpeed;
	MoveComp->MinAnalogWalkSpeed = 20.0f;
	MoveComp->BrakingDecelerationWalking = 2000.0f;
	MoveComp->BrakingDecelerationFalling = 1500.0f;

	// Create a camera boom (pulls in towards the player if there is a collision)
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = DefaultCameraArmLength;
	CameraBoom->SocketOffset = CameraSocketOffset;
	CameraBoom->bUsePawnControlRotation = true;
	CameraBoom->bDoCollisionTest = true;
	CameraBoom->ProbeSize = 12.0f;
	CameraBoom->ProbeChannel = ECC_Camera;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 12.0f;

	// Create a follow camera
	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;
}

void ADreamFarmCharacter::PostInitializeComponents()
{
	Super::PostInitializeComponents();
	CachedMovementComponent = GetCharacterMovement();
}

void ADreamFarmCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (!IsValid(CachedMovementComponent))
	{
		CachedMovementComponent = GetCharacterMovement();
	}

	// Clamp configured zoom limits safely and sync initial camera boom settings
	MinCameraArmLength = FMath::Max(100.0f, MinCameraArmLength);
	MaxCameraArmLength = FMath::Max(MinCameraArmLength, MaxCameraArmLength);
	DesiredCameraArmLength = FMath::Clamp(DefaultCameraArmLength, MinCameraArmLength, MaxCameraArmLength);

	if (IsValid(CameraBoom))
	{
		CameraBoom->TargetArmLength = DesiredCameraArmLength;
		CameraBoom->SocketOffset = CameraSocketOffset;
	}

	LocomotionState = EDreamFarmLocomotionState::Walking;
	if (IsValid(CachedMovementComponent))
	{
		CachedMovementComponent->MaxWalkSpeed = WalkSpeed;
	}
}

void ADreamFarmCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (!IsValid(CameraBoom))
	{
		SetActorTickEnabled(false);
		return;
	}

	const float NewArmLength = FMath::FInterpTo(CameraBoom->TargetArmLength, DesiredCameraArmLength, DeltaTime, CameraZoomInterpSpeed);
	if (FMath::IsNearlyEqual(NewArmLength, DesiredCameraArmLength, 0.5f))
	{
		CameraBoom->TargetArmLength = DesiredCameraArmLength;
		SetActorTickEnabled(false);
	}
	else
	{
		CameraBoom->TargetArmLength = NewArmLength;
	}
}

void ADreamFarmCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (!IsValid(PlayerInputComponent) || BoundInputComponent.Get() == PlayerInputComponent)
	{
		return;
	}

	UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!IsValid(EnhancedInputComponent))
	{
		UE_LOG(LogDreamFarm, Error, TEXT("'%s' failed to find an EnhancedInputComponent."), *GetNameSafe(this));
		return;
	}

	BoundInputComponent = PlayerInputComponent;
	FarmTools->BindInput(EnhancedInputComponent);

	// Jumping
	if (IsValid(JumpAction))
	{
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Started, this, &ACharacter::Jump);
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
	}

	// Moving
	if (IsValid(MoveAction))
	{
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ADreamFarmCharacter::Move);
	}

	// Looking
	if (IsValid(MouseLookAction))
	{
		EnhancedInputComponent->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &ADreamFarmCharacter::Look);
	}

	if (IsValid(LookAction))
	{
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &ADreamFarmCharacter::Look);
	}

	// Sprinting
	if (IsValid(SprintAction))
	{
		EnhancedInputComponent->BindAction(SprintAction, ETriggerEvent::Started, this, &ADreamFarmCharacter::HandleSprintStarted);
		EnhancedInputComponent->BindAction(SprintAction, ETriggerEvent::Completed, this, &ADreamFarmCharacter::HandleSprintCompleted);
		EnhancedInputComponent->BindAction(SprintAction, ETriggerEvent::Canceled, this, &ADreamFarmCharacter::HandleSprintCompleted);
	}

	// Camera Zoom
	if (IsValid(CameraZoomAction))
	{
		EnhancedInputComponent->BindAction(CameraZoomAction, ETriggerEvent::Triggered, this, &ADreamFarmCharacter::HandleCameraZoom);
	}
}

void ADreamFarmCharacter::Move(const FInputActionValue& Value)
{
	const FVector2D MovementVector = Value.Get<FVector2D>();
	DoMove(MovementVector.X, MovementVector.Y);
}

void ADreamFarmCharacter::Look(const FInputActionValue& Value)
{
	const FVector2D LookAxisVector = Value.Get<FVector2D>();
	DoLook(LookAxisVector.X, LookAxisVector.Y);
}

void ADreamFarmCharacter::HandleSprintStarted()
{
	SetLocomotionState(EDreamFarmLocomotionState::Sprinting);
}

void ADreamFarmCharacter::HandleSprintCompleted()
{
	SetLocomotionState(EDreamFarmLocomotionState::Walking);
}

void ADreamFarmCharacter::HandleCameraZoom(const FInputActionValue& Value)
{
	DoCameraZoom(Value.Get<float>());
}

void ADreamFarmCharacter::SetLocomotionState(EDreamFarmLocomotionState NewState)
{
	if (LocomotionState == NewState)
	{
		return;
	}

	LocomotionState = NewState;

	if (IsValid(CachedMovementComponent))
	{
		CachedMovementComponent->MaxWalkSpeed = (LocomotionState == EDreamFarmLocomotionState::Sprinting)
			? SprintSpeed
			: WalkSpeed;
	}
}

void ADreamFarmCharacter::DoMove(float Right, float Forward)
{
	if (!IsValid(Controller))
	{
		return;
	}

	const FRotator Rotation = Controller->GetControlRotation();
	const FRotator YawRotation(0.0f, Rotation.Yaw, 0.0f);

	const FVector ForwardDirection = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X);
	const FVector RightDirection = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y);

	AddMovementInput(ForwardDirection, Forward);
	AddMovementInput(RightDirection, Right);
}

void ADreamFarmCharacter::DoLook(float Yaw, float Pitch)
{
	if (!IsValid(Controller))
	{
		return;
	}

	AddControllerYawInput(Yaw);
	AddControllerPitchInput(Pitch);
}

void ADreamFarmCharacter::DoJumpStart()
{
	Jump();
}

void ADreamFarmCharacter::DoJumpEnd()
{
	StopJumping();
}

void ADreamFarmCharacter::DoCameraZoom(float ZoomAxis)
{
	if (FMath::IsNearlyZero(ZoomAxis) || !IsValid(CameraBoom))
	{
		return;
	}

	// Positive scroll zooms in (reduces arm length); negative scroll zooms out.
	const float TargetLength = FMath::Clamp(
		DesiredCameraArmLength - (ZoomAxis * CameraZoomStep),
		MinCameraArmLength,
		MaxCameraArmLength
	);

	if (!FMath::IsNearlyEqual(TargetLength, DesiredCameraArmLength, 0.1f))
	{
		DesiredCameraArmLength = TargetLength;
		SetActorTickEnabled(true);
	}
}

void ADreamFarmCharacter::ResetMovementState()
{
	SetLocomotionState(EDreamFarmLocomotionState::Walking);
	StopJumping();
}
