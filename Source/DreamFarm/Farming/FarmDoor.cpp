#include "Farming/FarmDoor.h"
#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

AFarmDoor::AFarmDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	USceneComponent* FixedRoot = CreateDefaultSubobject<USceneComponent>(TEXT("DoorRoot"));
	SetRootComponent(FixedRoot);
	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Hinge"));
	Hinge->SetupAttachment(FixedRoot);
	LeafCollision = CreateDefaultSubobject<UBoxComponent>(TEXT("LeafCollision"));
	LeafCollision->SetupAttachment(Hinge);
	LeafCollision->SetCollisionProfileName(TEXT("BlockAll"));
	LeafMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeafMesh"));
	LeafMesh->SetupAttachment(LeafCollision);
	LeafMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Handle = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Handle"));
	Handle->SetupAttachment(LeafCollision);
	Handle->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded())
	{
		LeafMesh->SetStaticMesh(Cube.Object);
		Handle->SetStaticMesh(Cube.Object);
	}
	for (int32 Index = 0; Index < 6; ++Index)
	{
		UStaticMeshComponent* Board = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Board%d"), Index));
		Board->SetupAttachment(LeafCollision);
		Board->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		if (Cube.Succeeded()) Board->SetStaticMesh(Cube.Object);
		Boards.Add(Board);
	}
}

void AFarmDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LeafCollision->SetBoxExtent(FVector(Thickness, Width, Height) * 0.5f);
	LeafCollision->SetRelativeLocation(FVector(0, Width * 0.5f, Height * 0.5f));
	LeafMesh->SetRelativeScale3D(FVector(Thickness, Width, Height) / 100.0f);
	Handle->SetRelativeLocation(FVector(Thickness * 0.5f + 4.0f, Width * 0.35f, 0));
	Handle->SetRelativeScale3D(FVector(8, 14, 14) / 100.0f);
	for (int32 Index = 0; Index < Boards.Num(); ++Index)
	{
		Boards[Index]->SetRelativeLocation(FVector(Thickness * 0.5f + 0.6f, -Width * 0.5f + (Index + 0.5f) * Width / Boards.Num(), 0));
		Boards[Index]->SetRelativeScale3D(FVector(1.2f, Width / Boards.Num() - 1.0f, Height - 4.0f) / 100.0f);
	}
	Progress = bInitiallyOpen ? 1.0f : 0.0f;
	State = bInitiallyOpen ? EFarmDoorState::Open : EFarmDoorState::Closed;
	ApplyAngle();
}

void AFarmDoor::BeginPlay()
{
	Super::BeginPlay();
	Progress = bInitiallyOpen ? 1.0f : 0.0f;
	State = bInitiallyOpen ? EFarmDoorState::Open : EFarmDoorState::Closed;
	ApplyAngle();
	for (UStaticMeshComponent* Board : Boards)
		Board->SetMaterial(0, LeafMesh->GetMaterial(0));
}

void AFarmDoor::ApplyAngle()
{
	const float Smooth = FMath::SmoothStep(0.0f, 1.0f, Progress);
	Hinge->SetRelativeRotation(FRotator(0, OpenAngle * Smooth * (bReverseDirection ? -1.0f : 1.0f), 0));
}

bool AFarmDoor::IsPawnInLeaf(float Angle) const
{
	if (!GetWorld()) return false;
	const FQuat Rotation = GetActorQuat() * FRotator(0, Angle, 0).Quaternion();
	const FVector Center = GetActorLocation() + Rotation.RotateVector(FVector(0, Width * 0.5f, Height * 0.5f));
	FCollisionObjectQueryParams Objects(ECC_Pawn);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(FarmDoorPawn), false, this);
	return GetWorld()->OverlapAnyTestByObjectType(Center, Rotation, Objects,
		FCollisionShape::MakeBox(FVector(Thickness, Width, Height) * 0.5f), Params);
}

bool AFarmDoor::CanInteract() const
{
	return State == EFarmDoorState::Closed || State == EFarmDoorState::Open;
}

FText AFarmDoor::GetPrompt() const
{
	return State == EFarmDoorState::Open ? NSLOCTEXT("FarmDoor", "Close", "E - Đóng cửa") : NSLOCTEXT("FarmDoor", "Open", "E - Mở cửa");
}

bool AFarmDoor::Interact()
{
	if (!CanInteract()) return false;
	State = State == EFarmDoorState::Closed ? EFarmDoorState::Opening : EFarmDoorState::Closing;
	SetActorTickEnabled(true);
	return true;
}

void AFarmDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bOpening = State == EFarmDoorState::Opening;
	const float Next = FMath::Clamp(Progress + (bOpening ? 1.0f : -1.0f) * DeltaSeconds / FMath::Max(0.1f, MoveDuration), 0.0f, 1.0f);
	const float Angle = OpenAngle * FMath::SmoothStep(0.0f, 1.0f, Next) * (bReverseDirection ? -1.0f : 1.0f);
	if (IsPawnInLeaf(Angle))
	{
		// Stop closing on a pawn and reopen. Opening waits until space is clear.
		if (!bOpening) State = EFarmDoorState::Opening;
		return;
	}
	Progress = Next;
	ApplyAngle();
	if (Progress >= 1.0f || Progress <= 0.0f)
	{
		State = Progress >= 1.0f ? EFarmDoorState::Open : EFarmDoorState::Closed;
		SetActorTickEnabled(false);
	}
}
