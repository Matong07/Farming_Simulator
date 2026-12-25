#include "Farming/FarmSoil.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

AFarmSoil::AFarmSoil()
{
	PrimaryActorTick.bCanEverTick = false;
	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("SoilRoot"));
	SetRootComponent(Root);
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("SoilMesh"));
	Mesh->SetupAttachment(Root);
	Clods = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("SoilClods"));
	Clods->SetupAttachment(Root);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Block(TEXT("/Game/DreamFarm/Environment/Meshes/Details/SM_A1_ChamferBlock.SM_A1_ChamferBlock"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Rock(TEXT("/Game/DreamFarm/Environment/Meshes/Details/SM_A1_Rock0.SM_A1_Rock0"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Dry(TEXT("/Game/DreamFarm/Environment/Materials/Detail/M_B_Earth.M_B_Earth"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wet(TEXT("/Game/DreamFarm/Environment/Materials/A1/M_A1_Door.M_A1_Door"));
	if (Block.Succeeded()) Mesh->SetStaticMesh(Block.Object);
	if (Rock.Succeeded()) Clods->SetStaticMesh(Rock.Object);
	if (Dry.Succeeded()) DryMaterial = Dry.Object;
	if (Wet.Succeeded()) WetMaterial = Wet.Object;
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Clods->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetPatchRadius(PatchRadius);
}

void AFarmSoil::BeginPlay()
{
	Super::BeginPlay();
	UpdateAppearance();
}

void AFarmSoil::SetPatchRadius(float Radius)
{
	PatchRadius = FMath::Max(1.0f, Radius);
	const float HalfX = PatchRadius * 1.5f;
	const float HalfY = PatchRadius * 0.9f;
	Mesh->SetRelativeScale3D(FVector(HalfX * 2, HalfY * 2, 2.5f) / 100.0f);
	Clods->ClearInstances();
	FRandomStream Random(391);
	for (int32 Index = 0; Index < 22; ++Index)
	{
		const FVector Position(Random.FRandRange(-HalfX * .88f, HalfX * .88f),
			Random.FRandRange(-HalfY * .85f, HalfY * .85f), 1.3f);
		const float Size = Random.FRandRange(.025f, .065f);
		Clods->AddInstance(FTransform(FRotator(0, Random.FRandRange(0, 360), 0), Position,
			FVector(Size * 1.4f, Size, Size * .42f)));
	}
	UpdateAppearance();
}

bool AFarmSoil::ContainsPoint(const FVector& Point) const
{
	const FVector Local = GetActorTransform().InverseTransformPosition(Point);
	return FMath::Abs(Local.X) <= PatchRadius * 1.5f && FMath::Abs(Local.Y) <= PatchRadius * .9f
		&& FMath::Abs(Local.Z) < 15.0f;
}

bool AFarmSoil::Water()
{
	if (bWatered) return false;
	bWatered = true;
	UpdateAppearance();
	return true;
}

void AFarmSoil::UpdateAppearance()
{
	UMaterialInterface* Material = bWatered ? WetMaterial : DryMaterial;
	if (Material)
	{
		Mesh->SetMaterial(0, Material);
		Clods->SetMaterial(0, Material);
	}
}
