using System;
using LibProsperoPkg;
using LibProsperoPkg.PKG;

// PKG MUTANT SHOP's home-screen tile, built with LibProsperoPKG 3.0. ContentId and Version come from param.json.
//   tilebuild <srcFolder> <outFolder>      build
//   tilebuild --validate <pkg>              the library's own acceptance checks and checksums
class Program {
  static int Main(string[] a) {
    if (a.Length == 2 && a[0] == "--validate") {
      var rep = ProsperoPkgValidator.Validate(a[1], "IV0000-PKGM00001_00-PKGMUTANTSHOP001");
      foreach (var c in rep.Checks) Console.WriteLine(c.Status + "  " + c.Name + "  " + c.Detail);
      Console.WriteLine("ACCEPTED=" + rep.Accepted + " WARNINGS=" + rep.HasWarnings);
      var sums = ProsperoPkgValidator.VerifyChecksums(a[1]);
      foreach (var c in sums.Checks) if (c.Status != ProsperoCheckStatus.Pass) Console.WriteLine("checksum " + c.Status + "  " + c.Name + "  " + c.Detail);
      Console.WriteLine("CHECKSUMS=" + sums.Accepted);
      return rep.Accepted && sums.Accepted ? 0 : 1;
    }
    if (a.Length < 2) { Console.Error.WriteLine("usage: tilebuild <srcFolder> <outFolder> | --validate <pkg>"); return 2; }
    var o = new ProsperoBuildOptions {
      Mode         = ProsperoPackageMode.Application,
      SourceFolder = a[0],
      OutputFolder = a[1],
      ContentId    = "",
      Version      = "",
    };
    var r = ProsperoPackageBuilder.Build(o, Console.WriteLine);
    if (r.Warnings != null) foreach (var w in r.Warnings) Console.WriteLine("WARNING: " + w);
    Console.WriteLine("OUTPUT=" + r.OutputPath);
    return 0;
  }
}
