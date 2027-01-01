S=/tmp/claude-0/s/551829093411/scratchpad; D=$S/u/ed/opt/unity/Editor/Data/DotNetSdk; cd /home/user/HUSTLE
R=""; for f in $D/packs/Microsoft.NETCore.App.Ref/*/ref/net10.0/*.dll; do R="$R -r:$f"; done
export DOTNET_ROOT=$D
$D/dotnet $D/sdk/*/Roslyn/bincore/csc.dll -nologo -noconfig -nostdlib+ -langversion:9.0 -nowarn:0649,0169,0414,0067,1701,1702,0660,0661,CS8632 -debug:portable -unsafe -define:UNITY_6000_6_OR_NEWER -define:UNITY_STANDALONE -main:Motore -out:$S/mo/motore.dll $R -r:$S/cs/Steam.dll $S/mo/*.cs Assets/Scripts/*.cs 2>&1 | sort -u
echo '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}' > $S/mo/motore.runtimeconfig.json
