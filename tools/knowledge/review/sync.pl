# Moves cards to and from the owner's review page (https://claude.ai/artifact/H8nmtGzCwuGvoh54FEj2dz).
#   perl tools/knowledge/review/sync.pl export [status...]   # default: reviewed
#       writes tools/knowledge/review/out/<id>.json, one page document per card, for ArtifactData
#       batch "set" into collection "cards". Each carries `version`: a fingerprint of exactly what
#       the owner is approving (kind, title, answer, warnings, quotes) and the pipeline verdict.
#   perl tools/knowledge/review/sync.pl fingerprint <dir>   # read-only JSON map for the card gates
#   perl tools/knowledge/review/sync.pl import <dir>          # dir = ArtifactData list out_dir
#       reads <dir>/decisions/<id>.json and applies them to tools/knowledge/cards/<id>.json:
#       approve → status "approved", approved_by "owner (review page)"; fix/reject → status
#       "draft" with owner_decision and owner_note. A decision whose fingerprint no longer matches
#       the card is ignored (the card changed after the owner saw it).
use strict; use warnings; use JSON::PP; use Digest::SHA qw(sha256_hex); use File::Basename; binmode STDOUT, ':utf8';
my $cards = 'tools/knowledge/cards'; my $out = 'tools/knowledge/review/out';
my $j = JSON::PP->new->utf8->canonical; my $pretty = JSON::PP->new->utf8->canonical->pretty;
sub read_raw { open my $h, '<:raw', $_[0] or die "$_[0]: $!"; local $/; <$h> }
sub load { $j->decode(read_raw($_[0])) }
sub fingerprint { my $c = shift; substr(sha256_hex($j->encode({ map { $_ => $c->{$_} } qw(kind title answer warnings quotes) })), 0, 16) }
sub review_gate {
    my ($dir, $id, $version, $digest) = @_;
    my $file = "$dir/$id.json";
    return { status => 'needs-fix', notes => ['Pipeline verdict is missing'] } unless -f $file;
    my $v = eval { load($file) };
    return { status => 'needs-fix', notes => ['Pipeline verdict is invalid'] }
        unless ref $v eq 'HASH' && ($v->{id} // '') eq $id && ref $v->{gates} eq 'HASH';
    return { status => 'needs-fix', notes => ['Pipeline verdict is stale for this card'] }
        unless ($v->{card_version} // '') eq $version && ($v->{card_sha256} // '') eq $digest;

    my @notes;
    for my $gate (qw(G1 G2 G3 G4 G5)) {
        my $result = $v->{gates}{$gate};
        unless (ref $result eq 'HASH' && ($result->{card_version} // '') eq $version
                && JSON::PP::is_bool($result->{pass}) && ref $result->{reasons} eq 'ARRAY'
                && defined $result->{by} && !ref $result->{by} && $result->{by} =~ /\S/
                && !grep { !defined $_ || ref $_ || $_ !~ /\S/ } @{$result->{reasons}}) {
            push @notes, "$gate: invalid or missing gate result";
            next;
        }
        next if $result->{pass} && !@{$result->{reasons}};
        push @notes, map { "$gate: $_" }
            @{$result->{reasons}} ? @{$result->{reasons}} : ('gate did not pass');
    }
    return { status => 'ready', notes => [] }
        if !@notes && ($v->{status} // '') eq 'ready';
    push @notes, 'Pipeline verdict did not mark this card ready' unless @notes;
    return { status => 'needs-fix', notes => \@notes };
}
my $cmd = shift // ''; my $order = 0;
if ($cmd eq 'export') {
    my $source = $ENV{KNOWLEDGE_REVIEW_CARDS} // $cards;
    my $target = $ENV{KNOWLEDGE_REVIEW_OUT} // $out;
    my $verdicts = $ENV{KNOWLEDGE_PIPELINE_VERDICTS} // 'tools/knowledge/pipeline/results/verdict';
    my %want = map { $_ => 1 } (@ARGV ? @ARGV : ('reviewed')); mkdir $target unless -d $target; my $n = 0;
    for my $f (sort glob "$source/*.json") {
        my $raw = read_raw($f); my $c = $j->decode($raw); $order++; next unless $want{$c->{status} // ''};
        my $id = basename($f, '.json');
        die "$f: invalid card identifier\n" unless $id =~ /\A[a-z0-9][a-z0-9-]*\z/ && ($c->{id} // '') eq $id;
        my %doc = (map { $_ => $c->{$_} } grep { exists $c->{$_} } qw(kind title answer warnings quotes asks conflict review batch));
        $doc{version} = fingerprint($c); $doc{order} = $order;
        $doc{gate} = review_gate($verdicts, $id, $doc{version}, sha256_hex($raw));
        open my $o, '>:raw', "$target/$id.json" or die; print $o $j->encode(\%doc); close $o; $n++;
        printf "%-36s %s\n", $c->{id}, $doc{version};
    }
    print "$n card(s) written to $target/\n";
}
elsif ($cmd eq 'fingerprint') {
    my $dir = shift or die "fingerprint needs a directory of card JSON files\n";
    die "fingerprint takes one directory\n" if @ARGV;
    opendir my $handle, $dir or die "$dir: $!";
    my @files = sort grep { /\.json\z/ && -f "$dir/$_" } readdir $handle;
    closedir $handle;
    my %versions;
    for my $file (@files) {
        my $id = basename($file, '.json');
        my $card = load("$dir/$file");
        die "$file: invalid card identifier\n"
            unless $id =~ /\A[a-z0-9][a-z0-9-]*\z/ && ref $card eq 'HASH'
                && ($card->{id} // '') eq $id;
        $versions{$id} = fingerprint($card);
    }
    print $j->encode(\%versions), "\n";
}
elsif ($cmd eq 'import') {
    my $dir = shift or die "import needs the out_dir of an ArtifactData list of 'decisions'\n";
    my ($ok, $stale, $missing) = (0, 0, 0);
    for my $f (sort glob "$dir/decisions/*.json") {
        my $id = basename($f, '.json'); my $d = load($f); $d = $d->{data} if ref $d->{data} eq 'HASH';
        my $cf = "$cards/$id.json"; unless (-f $cf) { print "no card file for decision $id\n"; $missing++; next }
        my $c = load($cf);
        if (($d->{version} // '') ne fingerprint($c)) { print "STALE  $id: the card changed after this decision; ignored\n"; $stale++; next }
        if ($d->{decision} eq 'approve') { $c->{status} = 'approved'; $c->{approved_by} = 'owner (review page)'; delete $c->{owner_note} }
        else { $c->{status} = 'draft'; $c->{approved_by} = ''; $c->{owner_decision} = $d->{decision}; $c->{owner_note} = $d->{note} // '' }
        $c->{owner_decided_at} = $d->{at} if $d->{at};
        open my $o, '>:raw', $cf or die; print $o $pretty->encode($c); close $o; $ok++;
        printf "%-8s %s%s\n", $d->{decision}, $id, ($d->{note} ? "  — $d->{note}" : '');
    }
    print "$ok applied, $stale stale, $missing without a card\n";
}
else { die "usage: sync.pl export [status...] | fingerprint <dir> | import <dir>\n" }
