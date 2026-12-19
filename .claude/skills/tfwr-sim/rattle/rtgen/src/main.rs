//! rtgen IN OUT: rewrites a crate root in Rust (as mkrattle.py's `rs` stage leaves it) into plain Rattle.
//!
//! Every rewrite is an edit of the text at a syntax node's span, so the rest of the file keeps its
//! layout, comments and line count (an error's line in OUT is near the same line of IN).
//!
//! - `#[cfg(..)]`, `#[cfg_attr(..)]` are evaluated and the false ones' nodes deleted (Rattle files have
//!   only `cfg(test)`).
//! - identifiers that are Rattle keywords (`gen`, `ghost`, `requires`, `ensures`) get a `_` suffix.
//! - casts to a number become `RtAs::<T>::rt_as(e)`, whose impls do what Rust's `as` does
//!   (truncating_cast between integers, FloatCast from floats, rounding_cast to floats).
//! - integer `+ - * << >>`, their assignments and unary `-` become `RtW::w_add(a, b)` and so on, which
//!   wrap on integers (as the sim's `overflow-checks = false` profile does) and go through `MaybeNan` on
//!   floats, as the dialect does. Constant contexts keep the operators.
//! - every struct and enum without a written `impl Drop` derives `Drop`; every function is `#[unconfined]`.
use proc_macro2::{LineColumn, Span, TokenStream, TokenTree};
use quote::ToTokens;
use std::collections::HashSet;
use syn::spanned::Spanned;
use syn::visit::{self, Visit};
use syn::{Attribute, BinOp, Expr, Item, Lit, Meta, Type, UnOp};

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Kind {
    // order at one position: closings (deepest first), insertions, openings (outermost first), and
    // last a replacement of the text that starts there
    Close,
    Insert,
    Open,
    Replace,
}

#[derive(Debug, Clone)]
struct Edit {
    start: usize,
    end: usize,
    kind: Kind,
    depth: i64,
    seq: usize,
    text: String,
}

struct Lines {
    starts: Vec<usize>,
    src: String,
}

impl Lines {
    fn new(src: &str) -> Lines {
        let mut starts = vec![0];
        for (i, b) in src.bytes().enumerate() {
            if b == b'\n' {
                starts.push(i + 1);
            }
        }
        Lines { starts, src: src.to_string() }
    }
    fn off(&self, lc: LineColumn) -> usize {
        let ls = self.starts[lc.line - 1];
        let line = &self.src[ls..];
        let mut col = 0;
        for (bi, _) in line.char_indices() {
            if col == lc.column {
                return ls + bi;
            }
            col += 1;
        }
        ls + line.len()
    }
}

const NUM_TYPES: &[&str] = &[
    "u8", "u16", "u32", "u64", "u128", "usize", "i8", "i16", "i32", "i64", "i128", "isize", "f32", "f64",
];
const KEYWORDS: &[&str] = &["gen", "ghost", "requires", "ensures"];

struct Gen<'a> {
    lines: &'a Lines,
    edits: Vec<Edit>,
    deleted: Vec<(usize, usize)>,
    depth: i64,
    in_const: usize,
    seq: usize,
    drop_impls: HashSet<String>,
    enums: Vec<String>,
    stats: std::collections::BTreeMap<&'static str, usize>,
    unknown_cfg: HashSet<String>,
    in_trait_fns: usize,
}

fn attrs_of_expr(e: &Expr) -> &[Attribute] {
    match e {
        Expr::Array(x) => &x.attrs,
        Expr::Assign(x) => &x.attrs,
        Expr::Async(x) => &x.attrs,
        Expr::Await(x) => &x.attrs,
        Expr::Binary(x) => &x.attrs,
        Expr::Block(x) => &x.attrs,
        Expr::Break(x) => &x.attrs,
        Expr::Call(x) => &x.attrs,
        Expr::Cast(x) => &x.attrs,
        Expr::Closure(x) => &x.attrs,
        Expr::Const(x) => &x.attrs,
        Expr::Continue(x) => &x.attrs,
        Expr::Field(x) => &x.attrs,
        Expr::ForLoop(x) => &x.attrs,
        Expr::Group(x) => &x.attrs,
        Expr::If(x) => &x.attrs,
        Expr::Index(x) => &x.attrs,
        Expr::Infer(x) => &x.attrs,
        Expr::Let(x) => &x.attrs,
        Expr::Lit(x) => &x.attrs,
        Expr::Loop(x) => &x.attrs,
        Expr::Macro(x) => &x.attrs,
        Expr::Match(x) => &x.attrs,
        Expr::MethodCall(x) => &x.attrs,
        Expr::Paren(x) => &x.attrs,
        Expr::Path(x) => &x.attrs,
        Expr::Range(x) => &x.attrs,
        Expr::RawAddr(x) => &x.attrs,
        Expr::Reference(x) => &x.attrs,
        Expr::Repeat(x) => &x.attrs,
        Expr::Return(x) => &x.attrs,
        Expr::Struct(x) => &x.attrs,
        Expr::Try(x) => &x.attrs,
        Expr::TryBlock(x) => &x.attrs,
        Expr::Tuple(x) => &x.attrs,
        Expr::Unary(x) => &x.attrs,
        Expr::Unsafe(x) => &x.attrs,
        Expr::While(x) => &x.attrs,
        Expr::Yield(x) => &x.attrs,
        _ => &[],
    }
}

fn attrs_of_item(i: &Item) -> &[Attribute] {
    match i {
        Item::Const(x) => &x.attrs,
        Item::Enum(x) => &x.attrs,
        Item::ExternCrate(x) => &x.attrs,
        Item::Fn(x) => &x.attrs,
        Item::ForeignMod(x) => &x.attrs,
        Item::Impl(x) => &x.attrs,
        Item::Macro(x) => &x.attrs,
        Item::Mod(x) => &x.attrs,
        Item::Static(x) => &x.attrs,
        Item::Struct(x) => &x.attrs,
        Item::Trait(x) => &x.attrs,
        Item::TraitAlias(x) => &x.attrs,
        Item::Type(x) => &x.attrs,
        Item::Union(x) => &x.attrs,
        Item::Use(x) => &x.attrs,
        _ => &[],
    }
}

impl<'a> Gen<'a> {
    fn s(&self, sp: Span) -> usize {
        self.lines.off(sp.start())
    }
    fn e(&self, sp: Span) -> usize {
        self.lines.off(sp.end())
    }
    fn push(&mut self, start: usize, end: usize, kind: Kind, depth: i64, text: String) {
        self.seq += 1;
        self.edits.push(Edit { start, end, kind, depth, seq: self.seq, text });
    }
    fn open(&mut self, at: usize, text: &str) {
        let d = self.depth;
        self.push(at, at, Kind::Open, d, text.to_string());
    }
    fn close(&mut self, at: usize, text: &str) {
        let d = self.depth;
        self.push(at, at, Kind::Close, d, text.to_string());
    }
    fn replace(&mut self, start: usize, end: usize, text: &str) {
        let k = if start == end { Kind::Insert } else { Kind::Replace };
        self.push(start, end, k, 0, text.to_string());
    }
    fn stat(&mut self, k: &'static str) {
        *self.stats.entry(k).or_insert(0) += 1;
    }

    // ---- cfg
    fn eval_cfg(&mut self, m: &Meta) -> bool {
        match m {
            Meta::Path(p) => {
                let n = p.to_token_stream().to_string();
                match n.as_str() {
                    "test" | "debug_assertions" | "windows" | "miri" => false,
                    "unix" => true,
                    _ => {
                        self.unknown_cfg.insert(n);
                        false
                    }
                }
            }
            Meta::NameValue(nv) => {
                let n = nv.path.to_token_stream().to_string();
                let v = nv.value.to_token_stream().to_string();
                match (n.as_str(), v.as_str()) {
                    ("target_endian", "\"little\"") => true,
                    ("target_pointer_width", "\"64\"") => true,
                    ("feature", _) => false,
                    _ => {
                        self.unknown_cfg.insert(format!("{n}={v}"));
                        false
                    }
                }
            }
            Meta::List(l) => {
                let n = l.path.to_token_stream().to_string();
                let args: Vec<Meta> = l
                    .parse_args_with(syn::punctuated::Punctuated::<Meta, syn::Token![,]>::parse_terminated)
                    .map(|p| p.into_iter().collect())
                    .unwrap_or_default();
                match n.as_str() {
                    "any" => args.iter().any(|a| self.eval_cfg(a)),
                    "all" => args.iter().all(|a| self.eval_cfg(a)),
                    "not" => !self.eval_cfg(&args[0]),
                    _ => {
                        self.unknown_cfg.insert(n);
                        false
                    }
                }
            }
        }
    }

    /// Deletes the node if a cfg is false (returns true), else deletes its true cfg attributes and
    /// rewrites its cfg_attrs.
    fn cfg_node(&mut self, attrs: &[Attribute], node: Span, trailing_comma: bool, trailing_semi: bool) -> bool {
        let mut false_cfg = false;
        for a in attrs {
            if a.path().is_ident("cfg") {
                if let Meta::List(l) = &a.meta {
                    let inner: Meta = syn::parse2(l.tokens.clone()).expect("cfg");
                    if !self.eval_cfg(&inner) {
                        false_cfg = true;
                    }
                }
            }
        }
        if false_cfg {
            let mut start = self.s(node);
            for a in attrs {
                start = start.min(self.s(a.span()));
            }
            let mut end = self.e(node);
            let src = &self.lines.src;
            let b = src.as_bytes();
            let mut j = end;
            while j < b.len() && (b[j] == b' ' || b[j] == b'\t') {
                j += 1;
            }
            if (trailing_comma && j < b.len() && b[j] == b',') || (trailing_semi && j < b.len() && b[j] == b';') {
                end = j + 1;
            }
            self.deleted.push((start, end));
            self.replace(start, end, "");
            self.stat("cfg-deleted");
            return true;
        }
        for a in attrs {
            if a.path().is_ident("cfg") {
                let (s, e) = (self.s(a.span()), self.e(a.span()));
                self.replace(s, e, "");
                self.stat("cfg-true-attr");
            } else if a.path().is_ident("cfg_attr") {
                if let Meta::List(l) = &a.meta {
                    let mut it = l
                        .parse_args_with(syn::punctuated::Punctuated::<Meta, syn::Token![,]>::parse_terminated)
                        .expect("cfg_attr")
                        .into_iter();
                    let pred = it.next().unwrap();
                    let rest: Vec<String> = it.map(|m| m.to_token_stream().to_string()).collect();
                    let (s, e) = (self.s(a.span()), self.e(a.span()));
                    if self.eval_cfg(&pred) {
                        let t: String = rest.iter().map(|r| format!("#[{r}]")).collect();
                        self.replace(s, e, &t);
                    } else {
                        self.replace(s, e, "");
                    }
                    self.stat("cfg_attr");
                }
            }
        }
        false
    }

    fn is_num_type(t: &Type) -> Option<String> {
        if let Type::Path(p) = t {
            if p.qself.is_none() && p.path.segments.len() == 1 {
                let n = p.path.segments[0].ident.to_string();
                if NUM_TYPES.contains(&n.as_str()) {
                    return Some(n);
                }
            }
        }
        None
    }

    /// The value of an integer literal, perhaps negated, and its text without suffix.
    fn int_lit(e: &Expr) -> Option<i128> {
        match e {
            Expr::Lit(l) => match &l.lit {
                Lit::Int(i) => i.base10_parse::<i128>().ok(),
                _ => None,
            },
            Expr::Unary(u) if matches!(u.op, UnOp::Neg(_)) => Self::int_lit(&u.expr).map(|v| -v),
            Expr::Paren(p) => Self::int_lit(&p.expr),
            _ => None,
        }
    }
    /// A literal, or a tree of them (operators, parentheses, an `if` whose branches end in them):
    /// its type comes from the context, so its operators stay.
    fn is_lit(e: &Expr) -> bool {
        match e {
            Expr::Lit(_) => true,
            Expr::Unary(u) if matches!(u.op, UnOp::Neg(_) | UnOp::Not(_)) => Self::is_lit(&u.expr),
            Expr::Paren(p) => Self::is_lit(&p.expr),
            Expr::Binary(b) => Self::is_lit(&b.left) && Self::is_lit(&b.right),
            Expr::If(i) => {
                Self::block_lit(&i.then_branch)
                    && match &i.else_branch {
                        Some((_, e)) => Self::is_lit(e),
                        None => false,
                    }
            }
            Expr::Block(b) => Self::block_lit(&b.block),
            _ => false,
        }
    }
    fn block_lit(b: &syn::Block) -> bool {
        match b.stmts.last() {
            Some(syn::Stmt::Expr(e, None)) => b.stmts.len() == 1 && Self::is_lit(e),
            _ => false,
        }
    }
    /// An integer or float literal with no suffix (its type comes from elsewhere).
    fn unsuffixed(e: &Expr) -> bool {
        match e {
            Expr::Lit(l) => match &l.lit {
                Lit::Int(i) => i.suffix().is_empty(),
                Lit::Float(f) => f.suffix().is_empty(),
                _ => false,
            },
            Expr::Unary(u) if matches!(u.op, UnOp::Neg(_)) => Self::unsuffixed(&u.expr),
            Expr::Paren(p) => Self::unsuffixed(&p.expr),
            _ => false,
        }
    }
    fn int_literal(e: &Expr) -> bool {
        match e {
            Expr::Lit(l) => matches!(l.lit, Lit::Int(_)),
            Expr::Paren(p) => Self::int_literal(&p.expr),
            _ => false,
        }
    }
    fn fits(v: i128, t: &str) -> bool {
        let (lo, hi): (i128, i128) = match t {
            "u8" => (0, u8::MAX as i128),
            "u16" => (0, u16::MAX as i128),
            "u32" => (0, u32::MAX as i128),
            "u64" | "usize" => (0, u64::MAX as i128),
            "u128" => (0, i128::MAX),
            "i8" => (i8::MIN as i128, i8::MAX as i128),
            "i16" => (i16::MIN as i128, i16::MAX as i128),
            "i32" => (i32::MIN as i128, i32::MAX as i128),
            "i64" | "isize" => (i64::MIN as i128, i64::MAX as i128),
            "i128" => (i128::MIN, i128::MAX),
            _ => return true, // to a float: exact for the sim's literals
        };
        v >= lo && v <= hi
    }

    /// A place with no side effects and no edits inside, which `a = f(a, b)` may name twice.
    fn pure_place(e: &Expr) -> bool {
        match e {
            Expr::Path(_) => true,
            Expr::Field(f) => Self::pure_place(&f.base),
            Expr::Index(i) => Self::pure_place(&i.expr) && (matches!(&*i.index, Expr::Lit(_)) || Self::pure_place(&i.index)),
            Expr::Unary(u) if matches!(u.op, UnOp::Deref(_)) => Self::pure_place(&u.expr),
            Expr::Paren(p) => Self::pure_place(&p.expr),
            _ => false,
        }
    }

    fn src(&self, sp: Span) -> String {
        self.lines.src[self.s(sp)..self.e(sp)].to_string()
    }

    fn visit_macro_body(&mut self, m: &syn::Macro) {
        let name = m.path.segments.last().map(|s| s.ident.to_string()).unwrap_or_default();
        let fmt = matches!(
            name.as_str(),
            "println" | "print" | "eprintln" | "eprint" | "format" | "write" | "writeln" | "panic" | "assert"
                | "assert_eq" | "assert_ne" | "debug_assert" | "debug_assert_eq" | "debug_assert_ne" | "vec"
                | "unreachable" | "format_args" | "todo" | "unimplemented"
        );
        if fmt {
            if let Ok(args) = m.parse_body_with(syn::punctuated::Punctuated::<Expr, syn::Token![,]>::parse_terminated) {
                for a in args.iter() {
                    self.visit_expr(a);
                }
                self.stat("macro-args");
                return;
            }
            // vec![x; n]
            let r: syn::Result<(Expr, Expr)> = m.parse_body_with(|input: syn::parse::ParseStream| {
                let a: Expr = input.parse()?;
                let _: syn::Token![;] = input.parse()?;
                let b: Expr = input.parse()?;
                Ok((a, b))
            });
            if let Ok((a, b)) = r {
                self.visit_expr(&a);
                self.visit_expr(&b);
                self.stat("macro-args");
                return;
            }
            self.stat("macro-unparsed");
        } else if name == "matches" {
            let r: syn::Result<Expr> = m.parse_body_with(|input: syn::parse::ParseStream| {
                let a: Expr = input.parse()?;
                let _: TokenStream = input.parse()?;
                Ok(a)
            });
            if let Ok(a) = r {
                self.visit_expr(&a);
            }
        } else {
            self.stat("macro-other");
        }
    }
}

impl<'a, 'ast> Visit<'ast> for Gen<'a> {
    fn visit_item(&mut self, i: &'ast Item) {
        let semi = matches!(i, Item::Macro(_));
        if self.cfg_node(attrs_of_item(i), i.span(), false, semi) {
            return;
        }
        match i {
            Item::Const(_) | Item::Static(_) => {
                self.in_const += 1;
                visit::visit_item(self, i);
                self.in_const -= 1;
            }
            Item::Struct(s) => {
                if !self.drop_impls.contains(&s.ident.to_string()) {
                    self.add_drop(&s.attrs, i.span());
                }
                visit::visit_item(self, i);
            }
            Item::Enum(en) => {
                if !self.drop_impls.contains(&en.ident.to_string()) {
                    self.add_drop(&en.attrs, i.span());
                }
                if en.generics.params.is_empty() && en.variants.iter().all(|v| v.fields.is_empty()) {
                    // its casts, beside it so that its module's privacy allows them
                    let at = self.e(i.span());
                    self.replace(at, at, &format!("\nrt_as_enum!({});", en.ident));
                    self.enums.push(en.ident.to_string());
                }
                visit::visit_item(self, i);
            }
            Item::Fn(f) => {
                self.unconfined(&f.attrs, i.span());
                if f.sig.constness.is_some() {
                    self.in_const += 1;
                    visit::visit_item(self, i);
                    self.in_const -= 1;
                } else {
                    visit::visit_item(self, i);
                }
            }
            Item::Macro(m) => {
                if m.mac.path.is_ident("macro_rules") {
                    self.stat("macro_rules");
                } else {
                    self.visit_macro_body(&m.mac);
                }
            }
            _ => visit::visit_item(self, i),
        }
    }
    fn visit_impl_item(&mut self, i: &'ast syn::ImplItem) {
        let (attrs, sp): (&[Attribute], Span) = match i {
            syn::ImplItem::Const(x) => (&x.attrs, x.span()),
            syn::ImplItem::Fn(x) => (&x.attrs, x.span()),
            syn::ImplItem::Type(x) => (&x.attrs, x.span()),
            syn::ImplItem::Macro(x) => (&x.attrs, x.span()),
            _ => (&[], i.span()),
        };
        if self.cfg_node(attrs, sp, false, false) {
            return;
        }
        match i {
            syn::ImplItem::Const(_) => {
                self.in_const += 1;
                visit::visit_impl_item(self, i);
                self.in_const -= 1;
            }
            syn::ImplItem::Fn(f) => {
                self.unconfined(&f.attrs, sp);
                if f.sig.constness.is_some() {
                    self.in_const += 1;
                    visit::visit_impl_item(self, i);
                    self.in_const -= 1;
                } else {
                    visit::visit_impl_item(self, i);
                }
            }
            _ => visit::visit_impl_item(self, i),
        }
    }
    fn visit_trait_item(&mut self, i: &'ast syn::TraitItem) {
        let (attrs, sp): (&[Attribute], Span) = match i {
            syn::TraitItem::Const(x) => (&x.attrs, x.span()),
            syn::TraitItem::Fn(x) => (&x.attrs, x.span()),
            syn::TraitItem::Type(x) => (&x.attrs, x.span()),
            syn::TraitItem::Macro(x) => (&x.attrs, x.span()),
            _ => (&[], i.span()),
        };
        if self.cfg_node(attrs, sp, false, false) {
            return;
        }
        if let syn::TraitItem::Fn(f) = i {
            self.unconfined(&f.attrs, sp);
        }
        if let syn::TraitItem::Const(_) = i {
            self.in_const += 1;
            visit::visit_trait_item(self, i);
            self.in_const -= 1;
            return;
        }
        visit::visit_trait_item(self, i);
    }
    fn visit_foreign_item(&mut self, i: &'ast syn::ForeignItem) {
        let (attrs, sp): (&[Attribute], Span) = match i {
            syn::ForeignItem::Fn(x) => (&x.attrs, x.span()),
            syn::ForeignItem::Static(x) => (&x.attrs, x.span()),
            _ => (&[], i.span()),
        };
        if self.cfg_node(attrs, sp, false, false) {
            return;
        }
        visit::visit_foreign_item(self, i);
    }
    fn visit_fn_arg(&mut self, a: &'ast syn::FnArg) {
        let attrs = match a {
            syn::FnArg::Typed(t) => &t.attrs,
            syn::FnArg::Receiver(r) => &r.attrs,
        };
        if self.cfg_node(attrs, a.span(), true, false) {
            return;
        }
        visit::visit_fn_arg(self, a);
    }
    fn visit_field(&mut self, f: &'ast syn::Field) {
        if self.cfg_node(&f.attrs, f.span(), true, false) {
            return;
        }
        visit::visit_field(self, f);
    }
    fn visit_variant(&mut self, v: &'ast syn::Variant) {
        if self.cfg_node(&v.attrs, v.span(), true, false) {
            return;
        }
        if let Some((_, d)) = &v.discriminant {
            self.in_const += 1;
            self.visit_expr(d);
            self.in_const -= 1;
            self.visit_fields(&v.fields);
            return;
        }
        visit::visit_variant(self, v);
    }
    fn visit_arm(&mut self, a: &'ast syn::Arm) {
        if self.cfg_node(&a.attrs, a.span(), true, false) {
            return;
        }
        visit::visit_arm(self, a);
    }
    fn visit_field_value(&mut self, f: &'ast syn::FieldValue) {
        if self.cfg_node(&f.attrs, f.span(), true, false) {
            return;
        }
        visit::visit_field_value(self, f);
    }
    fn visit_field_pat(&mut self, f: &'ast syn::FieldPat) {
        if self.cfg_node(&f.attrs, f.span(), true, false) {
            return;
        }
        visit::visit_field_pat(self, f);
    }
    fn visit_pat(&mut self, p: &'ast syn::Pat) {
        // patterns are constant: range bounds keep their operators
        self.in_const += 1;
        visit::visit_pat(self, p);
        self.in_const -= 1;
    }
    fn visit_stmt(&mut self, s: &'ast syn::Stmt) {
        match s {
            syn::Stmt::Local(l) => {
                if self.cfg_node(&l.attrs, s.span(), false, true) {
                    return;
                }
            }
            syn::Stmt::Expr(e, semi) => {
                if self.cfg_node(attrs_of_expr(e), s.span(), false, semi.is_none()) {
                    return;
                }
                // the expression's own attrs were handled
                self.visit_expr_inner(e);
                return;
            }
            syn::Stmt::Macro(m) => {
                if self.cfg_node(&m.attrs, s.span(), false, m.semi_token.is_none()) {
                    return;
                }
                self.visit_macro_body(&m.mac);
                return;
            }
            syn::Stmt::Item(_) => {}
        }
        visit::visit_stmt(self, s);
    }
    fn visit_expr(&mut self, e: &'ast Expr) {
        if self.cfg_node(attrs_of_expr(e), e.span(), true, false) {
            return;
        }
        self.visit_expr_inner(e);
    }
    fn visit_type(&mut self, t: &'ast Type) {
        let bounds = match t {
            Type::TraitObject(o) => Some(&o.bounds),
            Type::ImplTrait(i) => Some(&i.bounds),
            _ => None,
        };
        if let Type::Reference(r) = t {
            if matches!(&*r.elem, Type::TraitObject(_) | Type::ImplTrait(_)) {
                let (s0, e0) = (self.s(r.elem.span()), self.e(r.elem.span()));
                if let Some(l) = &r.lifetime {
                    self.visit_lifetime(l);
                }
                self.replace(s0, s0, "(");
                self.visit_type(&r.elem);
                self.replace(e0, e0, ")");
                return;
            }
        }
        if let Some(bounds) = bounds {
            let has_drop = bounds.iter().any(|b| matches!(b, syn::TypeParamBound::Trait(tb) if tb.path.is_ident("Drop")));
            if !has_drop {
                let at = self.e(t.span());
                self.replace(at, at, " + Drop");
                self.stat("dyn-impl-drop");
            }
        }
        if let Type::Array(a) = t {
            self.visit_type(&a.elem);
            self.in_const += 1;
            self.visit_expr(&a.len);
            self.in_const -= 1;
            return;
        }
        visit::visit_type(self, t);
    }
    fn visit_generic_argument(&mut self, g: &'ast syn::GenericArgument) {
        if let syn::GenericArgument::Const(_) = g {
            self.in_const += 1;
            visit::visit_generic_argument(self, g);
            self.in_const -= 1;
            return;
        }
        visit::visit_generic_argument(self, g);
    }
    fn visit_item_impl(&mut self, i: &'ast syn::ItemImpl) {
        // the impl's own parameters get Drop; a trait's methods keep the trait's signature
        self.visit_generics(&i.generics);
        self.visit_type(&i.self_ty);
        if let Some((_, p, _)) = &i.trait_ {
            self.visit_path(p);
            self.in_trait_fns += 1;
        }
        for it in &i.items {
            self.visit_impl_item(it);
        }
        if i.trait_.is_some() {
            self.in_trait_fns -= 1;
        }
    }
    fn visit_item_trait(&mut self, t: &'ast syn::ItemTrait) {
        self.visit_generics(&t.generics);
        for b in &t.supertraits {
            self.visit_type_param_bound(b);
        }
        self.in_trait_fns += 1;
        for it in &t.items {
            self.visit_trait_item(it);
        }
        self.in_trait_fns -= 1;
    }
    fn visit_signature(&mut self, s: &'ast syn::Signature) {
        if self.in_trait_fns > 0 {
            for a in &s.inputs {
                self.visit_fn_arg(a);
            }
            self.visit_return_type(&s.output);
            return;
        }
        visit::visit_signature(self, s);
    }
    fn visit_type_param(&mut self, p: &'ast syn::TypeParam) {
        let has_drop = p.bounds.iter().any(|b| matches!(b, syn::TypeParamBound::Trait(tb) if tb.path.is_ident("Drop")));
        if !has_drop {
            if let Some(last) = p.bounds.last() {
                let at = self.e(last.span());
                self.replace(at, at, " + Drop");
            } else {
                let at = self.e(p.ident.span());
                self.replace(at, at, ": Drop");
            }
            self.stat("param-drop");
        }
        visit::visit_type_param(self, p);
    }
    fn visit_macro(&mut self, m: &'ast syn::Macro) {
        self.visit_macro_body(m);
    }
}

impl<'a> Gen<'a> {
    fn add_drop(&mut self, attrs: &[Attribute], item: Span) {
        for a in attrs {
            if a.path().is_ident("derive") {
                if let Meta::List(l) = &a.meta {
                    let names: Vec<String> = l.tokens.clone().into_iter().map(|t| t.to_string()).collect();
                    if names.iter().any(|n| n == "Copy") {
                        self.stat("derive-copy-no-drop");
                        return;
                    }
                    let at = self.e(l.delimiter.span().open());
                    self.replace(at, at, "Drop, ");
                    self.stat("derive-drop");
                    return;
                }
            }
        }
        let at = self.s(item);
        self.replace(at, at, "#[derive(Drop)] ");
        self.stat("derive-drop");
    }
    fn unconfined(&mut self, _attrs: &[Attribute], item: Span) {
        let at = self.s(item);
        self.replace(at, at, "#[unconfined] ");
        self.stat("unconfined");
    }

    fn visit_expr_inner(&mut self, e: &Expr) {
        if self.in_const > 0 {
            match e {
                Expr::Const(_) | Expr::Closure(_) => {}
                _ => {
                    visit::visit_expr(self, e);
                    return;
                }
            }
        }
        match e {
            Expr::Const(_) => {
                self.in_const += 1;
                visit::visit_expr(self, e);
                self.in_const -= 1;
            }
            Expr::Closure(_) if self.in_const > 0 => {
                // a closure inside a const fn is still run-time code in the sim
                let saved = self.in_const;
                self.in_const = 0;
                visit::visit_expr(self, e);
                self.in_const = saved;
            }
            Expr::Repeat(r) => {
                self.visit_expr(&r.expr);
                self.in_const += 1;
                self.visit_expr(&r.len);
                self.in_const -= 1;
            }
            Expr::Binary(b) => {
                let (name, assign) = match b.op {
                    BinOp::Add(_) => ("add", false),
                    BinOp::Sub(_) => ("sub", false),
                    BinOp::Mul(_) => ("mul", false),
                    BinOp::Shl(_) => ("shl", false),
                    BinOp::Shr(_) => ("shr", false),
                    BinOp::AddAssign(_) => ("add", true),
                    BinOp::SubAssign(_) => ("sub", true),
                    BinOp::MulAssign(_) => ("mul", true),
                    BinOp::ShlAssign(_) => ("shl", true),
                    BinOp::ShrAssign(_) => ("shr", true),
                    _ => {
                        visit::visit_expr(self, e);
                        return;
                    }
                };
                if Self::is_lit(&b.left) && Self::is_lit(&b.right) {
                    self.stat("op-literals-kept");
                    visit::visit_expr(self, e);
                    return;
                }
                let shift = matches!(name, "shl" | "shr");
                // A literal amount is below the width (rustc refuses the rest), so the shift is exact;
                // and `1 << k` takes its type from the context, which a call would hide.
                if shift && (Self::int_literal(&b.right) || (!assign && Self::unsuffixed(&b.left))) {
                    self.stat("shift-kept");
                    visit::visit_expr(self, e);
                    return;
                }
                let (ls, le) = (self.s(b.left.span()), self.e(b.left.span()));
                let (os, oe) = (self.s(b.op.span()), self.e(b.op.span()));
                let (rs, re) = (self.s(b.right.span()), self.e(b.right.span()));
                if !assign && !shift && Self::is_lit(&b.left) {
                    // `1 - x`: x gives the type, so it is the receiver of `w_rev`, which computes `l op x`
                    let lt = self.src(b.left.span());
                    self.replace(ls, le, "");
                    self.replace(os, oe, "");
                    self.open(rs, &format!("crate::Rt{}::w_rev(", cap(name)));
                    self.close(re, &format!(", {lt})"));
                    self.stat("op-rev");
                    self.depth += 1;
                    self.visit_expr(&b.right);
                    self.depth -= 1;
                    return;
                }
                if !assign {
                    self.open(ls, &format!("crate::Rt{}::w_{name}(", cap(name)));
                    self.replace(os, oe, ",");
                    self.close(re, ")");
                    self.stat("op");
                } else if Self::pure_place(&b.left)
                    && !matches!(&*b.right, Expr::Reference(_) | Expr::Lit(syn::ExprLit { lit: Lit::Str(_), .. }))
                {
                    // (`s += &t` is text, which `s = f(s, ..)` would move out of its place)
                    let lt = self.src(b.left.span());
                    self.replace(os, oe, &format!("= crate::Rt{}::w_{name}({lt},", cap(name)));
                    self.close(re, ")");
                    self.stat("op-assign-place");
                } else {
                    self.open(ls, &format!("crate::Rt{}Assign::w_{name}_assign(&mut ", cap(name)));
                    self.replace(os, oe, ",");
                    self.close(re, ")");
                    self.stat("op-assign-ref");
                }
                let _ = le;
                self.depth += 1;
                self.visit_expr(&b.left);
                self.visit_expr(&b.right);
                self.depth -= 1;
            }
            Expr::Unary(u) if matches!(u.op, UnOp::Neg(_)) => {
                if Self::is_lit(&u.expr) {
                    visit::visit_expr(self, e);
                    return;
                }
                let (os, oe) = (self.s(u.op.span()), self.e(u.op.span()));
                let ee = self.e(u.expr.span());
                self.open(os, "crate::RtNeg::w_neg(");
                self.replace(os, oe, "");
                self.close(ee, ")");
                self.stat("neg");
                self.depth += 1;
                self.visit_expr(&u.expr);
                self.depth -= 1;
            }
            Expr::Cast(c) => {
                let Some(t) = Self::is_num_type(&c.ty) else {
                    visit::visit_expr(self, e);
                    return;
                };
                if let Some(v) = Self::int_lit(&c.expr) {
                    if Self::fits(v, &t) {
                        self.stat("cast-literal-kept");
                    } else {
                        // what Rust's `as` gives
                        let bits: u32 = match t.as_str() {
                            "u8" | "i8" => 8,
                            "u16" | "i16" => 16,
                            "u32" | "i32" => 32,
                            "u64" | "i64" | "usize" | "isize" => 64,
                            _ => 128,
                        };
                        let m = if bits == 128 { v as u128 } else { (v as u128) & ((1u128 << bits) - 1) };
                        let val: i128 = if t.starts_with('i') && bits < 128 && (m >> (bits - 1)) & 1 == 1 {
                            m as i128 - (1i128 << bits)
                        } else {
                            m as i128
                        };
                        let (s, en) = (self.s(e.span()), self.e(e.span()));
                        let text = if val < 0 { format!("({val}{t})") } else { format!("{val}{t}") };
                        self.replace(s, en, &text);
                        self.stat("cast-literal-folded");
                    }
                    return;
                }
                if Self::is_lit(&c.expr) {
                    self.stat("cast-literal-kept");
                    return;
                }
                let (es, ee) = (self.s(c.expr.span()), self.e(c.expr.span()));
                let te = self.e(c.ty.span());
                self.open(es, &format!("crate::RtAs::<{t}>::rt_as("));
                self.replace(ee, te, ")");
                self.stat("cast");
                self.depth += 1;
                self.visit_expr(&c.expr);
                self.depth -= 1;
            }
            Expr::Macro(m) => {
                self.visit_macro_body(&m.mac);
            }
            _ => visit::visit_expr(self, e),
        }
    }
}

fn keyword_idents(ts: TokenStream, lines: &Lines, out: &mut Vec<(usize, usize, String)>) {
    for t in ts {
        match t {
            TokenTree::Ident(i) => {
                let n = i.to_string();
                if KEYWORDS.contains(&n.as_str()) {
                    let sp = i.span();
                    out.push((lines.off(sp.start()), lines.off(sp.end()), format!("{n}_")));
                }
            }
            TokenTree::Group(g) => keyword_idents(g.stream(), lines, out),
            _ => {}
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let src = std::fs::read_to_string(&args[1]).expect("read");
    let lines = Lines::new(&src);
    let file = syn::parse_file(&src).expect("parse");
    let mut drop_impls = HashSet::new();
    for line in src.lines() {
        let l = line.trim_start();
        if let Some(r) = l.strip_prefix("impl Drop for ").or_else(|| l.strip_prefix("unsafe impl Drop for ")) {
            let n: String = r.chars().take_while(|c| c.is_alphanumeric() || *c == '_').collect();
            drop_impls.insert(n);
        } else if l.starts_with("impl<") && l.contains("> Drop for ") {
            let r = &l[l.find("> Drop for ").unwrap() + 11..];
            let n: String = r.chars().take_while(|c| c.is_alphanumeric() || *c == '_').collect();
            drop_impls.insert(n);
        }
    }
    let mut g = Gen {
        lines: &lines,
        edits: vec![],
        deleted: vec![],
        depth: 0,
        in_const: 0,
        seq: 0,
        drop_impls,
        enums: vec![],
        stats: Default::default(),
        unknown_cfg: HashSet::new(),
        in_trait_fns: 0,
    };
    g.visit_file(&file);
    // keywords as identifiers
    let ts: TokenStream = src.parse().expect("tokens");
    let mut kw = vec![];
    keyword_idents(ts, &lines, &mut kw);
    for (s, e, t) in kw {
        g.replace(s, e, &t);
        g.stat("keyword-ident");
    }
    // drop edits inside deleted nodes
    let deleted = g.deleted.clone();
    let mut edits: Vec<Edit> = g
        .edits
        .into_iter()
        .filter(|ed| {
            !deleted.iter().any(|&(s, e)| {
                ed.start >= s && ed.end <= e && !(ed.start == s && ed.end == e && ed.text.is_empty() && ed.kind == Kind::Replace)
            })
        })
        .collect();
    // nested deletions: keep only outermost
    let mut del_sorted = deleted.clone();
    del_sorted.sort();
    edits.retain(|ed| {
        if ed.kind == Kind::Replace && ed.text.is_empty() && deleted.contains(&(ed.start, ed.end)) {
            !del_sorted.iter().any(|&(s, e)| (s, e) != (ed.start, ed.end) && s <= ed.start && ed.end <= e)
        } else {
            true
        }
    });
    edits.sort_by(|a, b| {
        a.start.cmp(&b.start).then(a.kind.cmp(&b.kind)).then_with(|| match a.kind {
            Kind::Close => b.depth.cmp(&a.depth).then(b.seq.cmp(&a.seq)),
            Kind::Open => a.depth.cmp(&b.depth).then(a.seq.cmp(&b.seq)),
            Kind::Replace | Kind::Insert => a.seq.cmp(&b.seq),
        })
    });
    let mut out = String::with_capacity(src.len() * 2);
    let mut pos = 0;
    for ed in &edits {
        if ed.start < pos {
            if ed.end <= pos && ed.start == ed.end {
                // zero-width at a point already passed: only possible inside a replaced range
                panic!("edit inside an earlier replacement: {:?}", ed);
            }
            panic!("overlapping edit at byte {}: {:?} (line {})", ed.start, ed, src[..ed.start].matches('\n').count() + 1);
        }
        out.push_str(&src[pos..ed.start]);
        out.push_str(&ed.text);
        pos = ed.end;
    }
    out.push_str(&src[pos..]);
    std::fs::write(&args[2], out).expect("write");
    for (k, v) in &g.stats {
        eprintln!("{k:24} {v}");
    }
    if !g.unknown_cfg.is_empty() {
        eprintln!("unknown cfg (taken as false): {:?}", g.unknown_cfg);
    }
}

fn cap(n: &str) -> String {
    let mut c = n.chars();
    let f = c.next().unwrap().to_ascii_uppercase();
    format!("{f}{}", c.as_str())
}
