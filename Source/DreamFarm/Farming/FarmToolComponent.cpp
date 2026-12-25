#include "Farming/FarmToolComponent.h"
#include "Farming/FarmPlacementComponent.h"
#include "Farming/FarmSoil.h"
#include "Farming/FarmDoor.h"
#include "Player/DreamFarmPlayerController.h"
#include "UI/FarmInteractPrompt.h"
#include "Blueprint/UserWidget.h"
#include "TimerManager.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

UFarmToolComponent::UFarmToolComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UFarmToolComponent::BindInput(UEnhancedInputComponent* Input)
{
	if (!Input || BoundInput.Get() == Input)
	{
		return;
	}
	APawn* Pawn = Cast<APawn>(GetOwner());
	APlayerController* Controller = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
	ULocalPlayer* Player = Controller ? Controller->GetLocalPlayer() : nullptr;
	if (!Player)
	{
		return;
	}
	UEnhancedInputLocalPlayerSubsystem* Subsystem = Player->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>();
	if (!Subsystem)
	{
		return;
	}
	if (!ToolContext)
	{
		ToolContext = NewObject<UInputMappingContext>(this);
		HoeAction = NewObject<UInputAction>(this);
		WaterAction = NewObject<UInputAction>(this);
		UseAction = NewObject<UInputAction>(this);
		InteractAction = NewObject<UInputAction>(this);
		ToolContext->MapKey(HoeAction, EKeys::One);
		ToolContext->MapKey(WaterAction, EKeys::Two);
		ToolContext->MapKey(UseAction, EKeys::LeftMouseButton);
		ToolContext->MapKey(InteractAction, EKeys::E);
	}
	if (UEnhancedInputLocalPlayerSubsystem* Previous = InputSubsystem.Get())
	{
		Previous->RemoveMappingContext(ToolContext);
	}
	Subsystem->AddMappingContext(ToolContext, 1);
	InputSubsystem = Subsystem;
	BoundInput = Input;
	Input->BindAction(HoeAction, ETriggerEvent::Started, this, &UFarmToolComponent::SelectHoe);
	Input->BindAction(WaterAction, ETriggerEvent::Started, this, &UFarmToolComponent::SelectWateringCan);
	Input->BindAction(UseAction, ETriggerEvent::Started, this, &UFarmToolComponent::HandleUse);
	Input->BindAction(InteractAction, ETriggerEvent::Started, this, &UFarmToolComponent::HandleInteract);
	if (UWorld* World = GetWorld())
		World->GetTimerManager().SetTimer(InteractionTimer, this, &UFarmToolComponent::UpdateInteraction, 0.1f, true);
}

void UFarmToolComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UWorld* World = GetWorld()) World->GetTimerManager().ClearTimer(InteractionTimer);
	if (Prompt) Prompt->RemoveFromParent();
	if (UEnhancedInputLocalPlayerSubsystem* Subsystem = InputSubsystem.Get())
	{
		if (ToolContext)
		{
			Subsystem->RemoveMappingContext(ToolContext);
		}
	}
	Super::EndPlay(EndPlayReason);
}

void UFarmToolComponent::SelectTool(EFarmTool Tool)
{
	SelectedTool = Tool;
}

void UFarmToolComponent::SelectHoe() { SelectTool(EFarmTool::Hoe); }
void UFarmToolComponent::SelectWateringCan() { SelectTool(EFarmTool::WateringCan); }
void UFarmToolComponent::HandleUse() { UseTool(); }

void UFarmToolComponent::UpdateInteraction()
{
	FocusedDoor.Reset();
	APawn* Pawn = Cast<APawn>(GetOwner());
	APlayerController* Controller = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
	ADreamFarmPlayerController* FarmController = Cast<ADreamFarmPlayerController>(Controller);
	if (Controller && Controller->IsLocalController() && GetWorld() &&
		(!FarmController || FarmController->GetCurrentInputMode() == EDreamFarmInputMode::Gameplay))
	{
		FVector Eye;
		FRotator Rotation;
		Controller->GetPlayerViewPoint(Eye, Rotation);
		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(FarmInteract), false, Pawn);
		const float Range = 250.0f;
		if (GetWorld()->LineTraceSingleByChannel(Hit, Eye, Eye + Rotation.Vector() * (Range + FVector::Distance(Eye, Pawn->GetActorLocation())), ECC_Visibility, Params)
			&& FVector::DistSquared(Pawn->GetActorLocation(), Hit.ImpactPoint) <= FMath::Square(Range))
		{
			AFarmDoor* Door = Cast<AFarmDoor>(Hit.GetActor());
			if (Door && Door->CanInteract()) FocusedDoor = Door;
		}
		// An open leaf leaves the doorway empty. Keep the doorway focusable.
		if (!FocusedDoor.IsValid())
		{
			float BestDistance = FMath::Square(Range);
			for (TActorIterator<AFarmDoor> It(GetWorld()); It; ++It)
			{
				AFarmDoor* Door = *It;
				const FVector Target = Door->GetInteractionPoint();
				const float Distance = FVector::DistSquared(Pawn->GetActorLocation(), Target);
				if (!Door->CanInteract() || Distance > BestDistance ||
					FVector::DotProduct(Rotation.Vector(), (Target - Eye).GetSafeNormal()) < 0.8f) continue;
				FCollisionQueryParams Sight = Params;
				Sight.AddIgnoredActor(Door);
				if (!GetWorld()->LineTraceTestByChannel(Eye, Target, ECC_Visibility, Sight))
				{
					FocusedDoor = Door;
					BestDistance = Distance;
				}
			}
		}
		if (FocusedDoor.IsValid() && !Prompt)
		{
			Prompt = CreateWidget<UFarmInteractPrompt>(Controller, UFarmInteractPrompt::StaticClass());
			if (Prompt)
			{
				Prompt->AddToViewport(20);
				Prompt->SetVisibility(ESlateVisibility::HitTestInvisible);
			}
		}
	}
	if (Prompt)
	{
		if (AFarmDoor* Door = FocusedDoor.Get())
		{
			Prompt->SetPrompt(Door->GetPrompt());
			Prompt->SetVisibility(ESlateVisibility::HitTestInvisible);
		}
		else Prompt->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void UFarmToolComponent::HandleInteract()
{
	UpdateInteraction();
	if (AFarmDoor* Door = FocusedDoor.Get()) Door->Interact();
}

bool UFarmToolComponent::UseTool()
{
	AActor* Owner = GetOwner();
	UWorld* World = GetWorld();
	UFarmPlacementComponent* Placement = Owner ? Owner->FindComponentByClass<UFarmPlacementComponent>() : nullptr;
	if (!World || !Placement)
	{
		return false;
	}
	Placement->RefreshPlacement();
	if (Placement->GetPlacementResult() != EFarmPlacementResult::Valid)
	{
		return false;
	}
	const FTransform Target = Placement->GetPlacementTransform();
	const FVector Point = Target.GetLocation();
	const float Radius = Placement->GetPlacementRadius();
	AFarmSoil* Existing = nullptr;
	for (TActorIterator<AFarmSoil> It(World); It; ++It)
	{
		const bool bMatches = SelectedTool == EFarmTool::WateringCan ? It->ContainsPoint(Point)
			: FVector::DistSquared(It->GetActorLocation(), Point) < FMath::Square(Radius * 3.5f);
		if (bMatches)
		{
			Existing = *It;
			break;
		}
	}
	if (SelectedTool == EFarmTool::WateringCan)
	{
		return Existing && Existing->Water();
	}
	if (SelectedTool != EFarmTool::Hoe || Existing)
	{
		return false;
	}
	FTransform SpawnTransform(Target.GetRotation(), Point + Target.GetUnitAxis(EAxis::Z) * 1.3f);
	AFarmSoil* Soil = World->SpawnActorDeferred<AFarmSoil>(AFarmSoil::StaticClass(), SpawnTransform);
	if (!Soil)
	{
		return false;
	}
	Soil->FinishSpawning(SpawnTransform);
	Soil->SetPatchRadius(Radius);
	return true;
}
